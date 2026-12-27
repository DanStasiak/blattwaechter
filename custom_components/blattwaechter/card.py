"""What the card on a dashboard needs to know: a short version of each running planting."""

from __future__ import annotations

from typing import Any

from homeassistant.util import dt as dt_util

from .status import active, growth, phase
from .store import Journal

FIELDS = (
    "title", "status", "clock", "entities", "ranges", "health",
    "aiDaily", "aiFault", "carePlan", "video",
)  # fmt: skip
MAX_TEXT = 600


def _newest(rows: Any, **want: str) -> dict[str, Any] | None:
    """The row with the latest date. Of two on one day the later one counts."""
    best = None
    for row in rows if isinstance(rows, list) else []:
        if not isinstance(row, dict) or any(row.get(k) != v for k, v in want.items()):
            continue
        if best is None or str(row.get("date") or "") >= str(best.get("date") or ""):
            best = row
    return best


def _words(plant: dict[str, Any], texts: list[Any]) -> dict[str, dict[str, str]]:
    """The translations a person stored for exactly these texts."""
    wanted = {t for t in texts if isinstance(t, str) and t}
    return {
        row["en"]: {"de": row["de"]}
        for row in plant.get("tr") or []
        if isinstance(row, dict)
        and row.get("en") in wanted
        and isinstance(row.get("de"), str)
    }


def summary(journal: Journal) -> list[dict[str, Any]]:
    """Every running planting in short, in the order of the journal."""
    out, today = [], dt_util.now().date()
    for key, (plant, planting) in active(journal).items():
        item = {f: planting[f] for f in FIELDS if planting.get(f) is not None}
        logs = [planting.get("entries")]
        stages = planting.get("stages")
        if isinstance(stages, dict):
            logs += [s.get("entries") for s in stages.values() if isinstance(s, dict)]
        entry = _newest([e for e in map(_newest, logs) if e])
        note = str(entry.get("text") or "") if entry else ""
        health = item.get("health") if isinstance(item.get("health"), dict) else {}
        clock = item.get("clock") if isinstance(item.get("clock"), dict) else {}
        out.append(
            {
                **item,
                "key": key,
                "phase": phase(planting),
                "growth": growth(planting, today),
                "name": plant.get("name"),
                "feed": _newest(planting.get("care"), kind="feed"),
                "photo": _newest(
                    plant.get("photos"), kind="grow", gid=str(planting["gid"])
                ),
                "entry": {"date": entry.get("date"), "text": note[:MAX_TEXT]}
                if note
                else None,
                "words": _words(
                    plant,
                    [
                        item.get("title"),
                        item.get("status"),
                        plant.get("name"),
                        health.get("text"),
                        health.get("tip"),
                        note,
                        *(
                            p.get("name")
                            for p in clock.get("phases") or []
                            if isinstance(p, dict)
                        ),
                    ],
                ),
            }
        )
    return out
