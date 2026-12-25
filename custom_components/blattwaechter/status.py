"""What needs attention right now: the same rules the page uses."""

from __future__ import annotations

import re
from datetime import date
from typing import Any

from homeassistant.core import HomeAssistant

from .store import Journal

RE_OVER = re.compile(r"finish|fail|unknown|cured|frozen|done|harvested", re.IGNORECASE)
HEALTH_DAYS = 3
RANGED = ("temp", "hum", "vpd", "tank")


def is_active(planting: dict[str, Any]) -> bool:
    """Still growing or drying."""
    return not RE_OVER.search(str(planting.get("status") or ""))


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


def reasons(hass: HomeAssistant, planting: dict[str, Any], today: date) -> list[str]:
    """Return keys such as "temp_high", "soil_dry" or "feed_overdue"."""
    out: list[str] = []
    entities = planting.get("entities") or {}
    ranges = planting.get("ranges") or {}

    def reading(key: str) -> float | None:
        state = hass.states.get(str(entities.get(key) or ""))
        return number(state.state) if state else None

    for key in RANGED:
        limits = ranges.get(key) or {}
        if (value := reading(key)) is None:
            continue
        low, high = number(limits.get("lo")), number(limits.get("hi"))
        if low is not None and value < low:
            out.append(f"{key}_low")
        if high is not None and value > high:
            out.append(f"{key}_high")
    line, soil = number(entities.get("waterLine")), reading("moist")
    if line and soil is not None and soil < line:
        out.append("soil_dry")
    every = number((planting.get("carePlan") or {}).get("everyDays"))
    fed = [
        day
        for row in planting.get("care") or []
        if isinstance(row, dict)
        and row.get("kind") == "feed"
        and (day := parse_day(row.get("date")))
    ]
    if every and fed and (today - max(fed)).days > every:
        out.append("feed_overdue")
    if (verdict := health(planting, today)) and verdict["level"] == "poor":
        out.append("health_poor")
    return out
