"""What needs attention right now: the same rules the page uses."""

from __future__ import annotations

import re
from datetime import date
from typing import Any

from homeassistant.core import HomeAssistant

from . import family
from .store import Journal

RE_OVER = re.compile(r"finish|fail|unknown|cured|frozen|done|harvested", re.IGNORECASE)
# The first match counts. Everything else is still growing.
PHASES = (
    ("failed", re.compile(r"fail", re.IGNORECASE)),
    ("finished", re.compile(r"finish|unknown|cured|frozen|done", re.IGNORECASE)),
    ("harvested", re.compile(r"harvested", re.IGNORECASE)),
    ("drying", re.compile(r"drying", re.IGNORECASE)),
    ("storage", re.compile(r"storage|curing|final check", re.IGNORECASE)),
)
HEALTH_DAYS = 3
# How a plant looks while it grows. The page and the cards draw it.
GROWTH = ("seedling", "young", "stretch", "flower", "bud", "ripe")
GROWTH_WORDS = (
    ("ripe", re.compile(r"\bripe\b|\bready\b|\bflush|erntereif", re.IGNORECASE)),
    ("bud", re.compile(r"\bbud|knosp|fruit|frucht|swell|ripening", re.IGNORECASE)),
    ("stretch", re.compile(r"stretch|streck", re.IGNORECASE)),
    ("flower", re.compile(r"flower|bloom|blüte|blüht", re.IGNORECASE)),
    (
        "seedling",
        re.compile(r"seedling|germinat|keim|sprout|rooted|cutting|steckling", re.I),
    ),
)
SEEDLING_DAYS = 14
FLOWER_DAYS = 21
GROWTH_AI_DAYS = 7
RANGED = ("temp", "hum", "vpd", "tank")


def is_active(planting: dict[str, Any]) -> bool:
    """Still growing or drying."""
    return not RE_OVER.search(str(planting.get("status") or ""))


def phase(planting: dict[str, Any]) -> str:
    """growing, harvested, drying, storage, finished or failed."""
    text = str(planting.get("status") or "")
    return next((name for name, words in PHASES if words.search(text)), "growing")


def phases(journal: Journal, plant_id: str) -> dict[str, str]:
    """The phase of every planting of a plant, finished ones included."""
    record = journal.all("plants").get(plant_id)
    return {
        f"{plant_id}.{planting['gid']}": phase(planting)
        for planting in (record["data"].get("grows") or [] if record else [])
        if isinstance(planting, dict) and planting.get("gid")
    }


def active(journal: Journal) -> dict[str, tuple[dict[str, Any], dict[str, Any]]]:
    """Every running planting: {"<plant>.<planting>": (plant, planting)}."""
    return {
        f"{plant_id}.{planting['gid']}": (record["data"], planting)
        for plant_id, record in journal.all("plants").items()
        for planting in record["data"].get("grows") or []
        if isinstance(planting, dict) and planting.get("gid") and is_active(planting)
    }


def parse_day(value: Any) -> date | None:
    """Return a date or None."""
    try:
        return date.fromisoformat(str(value))
    except ValueError:
        return None


def number(value: Any) -> float | None:
    """Return a finite number or None."""
    if isinstance(value, bool):
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if abs(result) < 1e12 else None


def day_count(planting: dict[str, Any], today: date) -> int | None:
    """Day 1 is the first day."""
    start = parse_day((planting.get("clock") or {}).get("day1"))
    return (today - start).days + 1 if start and start <= today else None


def growth(planting: dict[str, Any], today: date) -> str | None:
    """The growth stage: chosen, reached, seen by the AI, or worked out. None once harvested."""
    if phase(planting) != "growing":
        return None
    if planting.get("growth") in GROWTH:
        return planting["growth"]
    clock = planting.get("clock") if isinstance(planting.get("clock"), dict) else {}
    harvest = clock.get("harvest") if isinstance(clock.get("harvest"), dict) else {}
    if (start := parse_day(harvest.get("from"))) and start <= today:
        return "ripe"
    seen = planting.get("growthAi")
    if isinstance(seen, dict) and seen.get("stage") in GROWTH:
        made = parse_day(seen.get("date"))
        if made and 0 <= (today - made).days <= GROWTH_AI_DAYS:
            return seen["stage"]
    running = [
        str(row.get("name") or "")
        for row in clock.get("phases") or []
        if isinstance(row, dict)
        and not row.get("to")
        and (begun := parse_day(row.get("from")))
        and begun <= today
    ]
    for text in (*running[-1:], str(planting.get("status") or "")):
        for name, words in GROWTH_WORDS:
            if words.search(text):
                return name
    if (flower := parse_day(clock.get("flower"))) and flower <= today:
        return "flower" if (today - flower).days < FLOWER_DAYS else "bud"
    day = day_count({"clock": clock}, today)
    return "seedling" if day and day <= SEEDLING_DAYS else "young"


def health(planting: dict[str, Any], today: date) -> dict[str, Any] | None:
    """The last verdict, unless it is too old."""
    verdict = planting.get("health")
    if not isinstance(verdict, dict) or verdict.get("level") not in (
        "good",
        "fair",
        "poor",
    ):
        return None
    made = parse_day(verdict.get("date"))
    return verdict if made and (today - made).days <= HEALTH_DAYS else None


def reasons(
    hass: HomeAssistant, key: str, planting: dict[str, Any], today: date
) -> list[str]:
    """Return keys such as "temp_high", "soil_dry" or "feed_overdue"."""
    out: list[str] = []
    stage = phase(planting)
    entities = planting.get("entities") or {}
    ranges = planting.get("ranges") or {}

    def reading(kind: str) -> float | None:
        state = hass.states.get(str(entities.get(kind) or ""))
        return number(state.state) if state else None

    for kind in RANGED:
        limits = ranges.get(kind) or {}
        if (value := reading(kind)) is None:
            continue
        low, high = number(limits.get("lo")), number(limits.get("hi"))
        if low is not None and value < low:
            out.append(f"{kind}_low")
        if high is not None and value > high:
            out.append(f"{kind}_high")
    line, soil = number(entities.get("waterLine")), reading("moist")
    if stage == "growing" and line and soil is not None and soil < line:
        # One alert is enough: Wasserwächter warns when it watches the same probe.
        probe = entities.get("moist")
        if not any(zone["probe"] == probe for zone in family.zones(hass, key)):
            out.append("soil_dry")
    if stage == "drying" and (air := family.drying(hass, planting)):
        if air["humidity"] > air["limit"]:
            out.append("drying_humid")
    every = number((planting.get("carePlan") or {}).get("everyDays"))
    fed = [
        day
        for row in planting.get("care") or []
        if isinstance(row, dict)
        and row.get("kind") == "feed"
        and (day := parse_day(row.get("date")))
    ]
    if stage == "growing" and every and fed and (today - max(fed)).days > every:
        out.append("feed_overdue")
    fault = planting.get("aiFault") or {}
    if planting.get("aiDaily") and fault.get("code") == "no_picture":
        out.append("no_picture")
    verdict = health(planting, today)
    if verdict and verdict["level"] == "poor":
        out.append("health_poor")
    if verdict and verdict["level"] != "good" and stage == "growing":
        # A drooping plant in wet soil needs no water, it needs air at its roots.
        if any(z["wet_hours"] >= family.WET_HOURS for z in family.zones(hass, key)):
            out.append("too_wet")
    return out
