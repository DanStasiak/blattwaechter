"""What the other guardians say about a planting.

The common language is described in docs/FAMILY.md: every guardian puts the
attribute `guardian` on the entities the others may read. Nothing here needs
the others to be installed.
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

WATER = "wasserwaechter"
AIR = "luftwaechter"
# Above this a hanging harvest dries too slowly and mold gets its chance.
DRYING_HUM = 65


def said(hass: HomeAssistant, domain: str, guardian: str) -> Iterator[State]:
    """Entities of another guardian that are alive."""
    return (
        state
        for state in hass.states.async_all(domain)
        if state.attributes.get("guardian") == guardian
        and state.state not in ("unavailable", "unknown")
    )


def _finite(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if abs(result) < 1e12 else None


def zones(hass: HomeAssistant, key: str) -> list[dict[str, Any]]:
    """The zones of Wasserwächter that water this planting."""
    return [
        {
            "zone": state.attributes.get("zone"),
            "name": state.attributes.get("zone_name"),
            "reasons": list(state.attributes.get("reasons") or []),
            "level": state.attributes.get("level"),
            "probe": state.attributes.get("dry_probe"),
            "resting": bool(state.attributes.get("harvested")),
        }
        for state in said(hass, "binary_sensor", WATER)
        if state.attributes.get("planting") == key
    ]


def _area(hass: HomeAssistant, entity_id: str) -> str | None:
    """The area of an entity, or of its device."""
    if (entry := er.async_get(hass).async_get(entity_id)) is None:
        return None
    if entry.area_id or not entry.device_id:
        return entry.area_id
    device = dr.async_get(hass).async_get(entry.device_id)
    return device.area_id if device else None


def drying(hass: HomeAssistant, planting: dict[str, Any]) -> dict[str, Any] | None:
    """The air around a drying harvest: from its own sensor, else from Luftwächter."""
    sensor = str((planting.get("entities") or {}).get("dhum") or "")
    own = hass.states.get(sensor) if sensor else None
    value = _finite(own.state) if own else None
    key = planting.get("dryRoom") or (_area(hass, sensor) if sensor else None)
    room = next(
        (
            state.attributes
            for state in said(hass, "sensor", AIR)
            if key and state.attributes.get("room") == key
        ),
        {},
    )
    if value is None:
        value = _finite(room.get("humidity"))
    if value is None:
        return None
    limits = (planting.get("ranges") or {}).get("dhum") or {}
    limit = _finite(limits.get("hi"))
    return {
        "humidity": round(value, 1),
        "limit": DRYING_HUM if limit is None else limit,
        "room": room.get("room_name"),
        "advice": room.get("headline"),
    }
