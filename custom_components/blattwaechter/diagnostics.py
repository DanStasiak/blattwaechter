"""Diagnostics for bug reports: numbers only, no names, texts, photos or places."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from . import ai
from .const import DOMAIN, VERSION
from .status import active, day_count, health, phase, reasons


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Describe the journal without its content."""
    journal, today = hass.data[DOMAIN], dt_util.now().date()
    return {
        "version": VERSION,
        "options": dict(entry.options),
        "ai_task": ai.available(hass),
        "varieties": len(journal.all("plants")),
        "equipment": len(journal.all("equipment")),
        "running": [
            {
                "day": day_count(planting, today),
                "sensors": {
                    kind: (state.state in ("unknown", "unavailable") and state.state)
                    or "ok"
                    if (state := hass.states.get(str(entity)))
                    else "missing"
                    for kind, entity in (planting.get("entities") or {}).items()
                    if isinstance(entity, str)
                },
                "phase": phase(planting),
                "ranges": planting.get("ranges"),
                "daily_ai_check": bool(planting.get("aiDaily")),
                "health": (health(planting, today) or {}).get("level"),
                "attention": reasons(hass, key, planting, today),
            }
            for key, (_, planting) in active(journal).items()
        ],
    }
