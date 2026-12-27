"""Changes made by actions: the same shapes the page writes."""

from __future__ import annotations

import copy
from typing import Any

from .status import GROWTH, phase
from .store import Journal, JournalError

STAGES = ("grow", "dry", "cure", "quality")
HEALTH = ("good", "fair", "poor", "unknown")


def find_planting(journal: Journal, key: str) -> tuple[str, dict[str, Any], int]:
    """Return (plant id, copy of the plant, index of the planting) for "<plant>.<planting>"."""
    plant_id, _, gid = key.partition(".")
    record = journal.get("plants", plant_id) if plant_id else None
    if record is None:
        raise JournalError("not_found", f"No plant for {key}")
    plant = copy.deepcopy(record["data"])
    for index, planting in enumerate(plant.get("grows") or []):
        if planting.get("gid") == gid:
            return plant_id, plant, index
    raise JournalError("not_found", f"No planting {key}")


def add_entry(
    journal: Journal, key: str, *, date: str, text: str, stage: str = "grow"
) -> None:
    """Add a log entry to a planting."""
    if stage not in STAGES:
        raise JournalError("invalid_argument", "Unknown stage")
    plant_id, plant, index = find_planting(journal, key)
    planting = plant["grows"][index]
    slot = planting.setdefault("stages", {}).setdefault(stage, {})
    slot.setdefault("entries", []).append({"date": date, "text": text[:4000]})
    if slot.get("status") in (None, "", "Not started"):
        slot["status"] = "In progress"
    journal.write(
        "plants", plant_id, {"grows": plant["grows"], "updatedAt": date}, merge=True
    )


def add_care(journal: Journal, key: str, row: dict[str, Any]) -> None:
    """Add a watering or feeding to a planting."""
    plant_id, plant, index = find_planting(journal, key)
    if row.get("mlPerL") and row.get("litres"):
        row["ml"] = round(row["mlPerL"] * row["litres"], 1)
    plant["grows"][index].setdefault("care", []).append(row)
    journal.write(
        "plants",
        plant_id,
        {"grows": plant["grows"], "updatedAt": row["date"]},
        merge=True,
    )


def set_health(
    journal: Journal,
    key: str,
    *,
    date: str,
    level: str,
    text: str,
    by: str,
    tip: str = "",
    growth: str | None = None,
) -> None:
    """Store how a planting is doing, and the growth stage the AI saw."""
    if level not in HEALTH:
        raise JournalError("invalid_argument", "Unknown level")
    plant_id, plant, index = find_planting(journal, key)
    health = {"level": level, "date": date, "by": by, "text": text[:500]}
    if tip:
        health["tip"] = tip[:300]
    plant["grows"][index]["health"] = health
    if by == "AI":
        plant["grows"][index].pop("aiFault", None)
    if growth in GROWTH:
        plant["grows"][index]["growthAi"] = {"stage": growth, "date": date}
    journal.write(
        "plants", plant_id, {"grows": plant["grows"], "updatedAt": date}, merge=True
    )


def add_photo(
    journal: Journal, key: str, blob_id: str, *, date: str, caption: str, stage: str
) -> None:
    """Attach a stored photo to a planting."""
    if stage not in STAGES:
        raise JournalError("invalid_argument", "Unknown stage")
    plant_id, plant, index = find_planting(journal, key)
    photos = [
        *(plant.get("photos") or []),
        {
            "id": blob_id,
            "kind": "grow",
            "gid": plant["grows"][index]["gid"],
            "stage": stage,
            "date": date,
            "caption": caption[:300],
        },
    ]
    journal.write("plants", plant_id, {"photos": photos, "updatedAt": date}, merge=True)


def add_check(
    journal: Journal, key: str, *, date: str, text: str, blob_id: str
) -> None:
    """Keep the daily look of the AI: one entry and one picture a day, in the current stage."""
    plant_id, plant, index = find_planting(journal, key)
    planting = plant["grows"][index]
    stage = {"drying": "dry", "storage": "cure"}.get(phase(planting), "grow")
    slot = planting.setdefault("stages", {}).setdefault(stage, {})
    entries = slot.setdefault("entries", [])
    if any(row.get("by") == "AI" and row.get("date") == date for row in entries):
        return
    if text:
        entries.append({"date": date, "text": text[:4000], "by": "AI"})
    photo = {
        "id": blob_id,
        "kind": "grow",
        "gid": planting["gid"],
        "stage": stage,
        "date": date,
        "by": "AI",
    }
    journal.write(
        "plants",
        plant_id,
        {
            "grows": plant["grows"],
            "photos": [*(plant.get("photos") or []), photo],
            "updatedAt": date,
        },
        merge=True,
    )


def set_fault(journal: Journal, key: str, *, code: str, date: str) -> None:
    """Remember that the daily check did not work, and since when."""
    try:
        plant_id, plant, index = find_planting(journal, key)
    except JournalError:
        return
    planting = plant["grows"][index]
    old = planting.get("aiFault") or {}
    since = old.get("since", date) if old.get("code") == code else date
    planting["aiFault"] = {"code": code, "since": since, "date": date}
    journal.write("plants", plant_id, {"grows": plant["grows"]}, merge=True)
