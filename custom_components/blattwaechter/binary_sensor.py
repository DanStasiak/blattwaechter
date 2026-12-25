"""Does a planting need attention?"""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .entity import PlantingEntity, follow
from .status import reasons
from .store import Journal

PARALLEL_UPDATES = 0


class AttentionSensor(PlantingEntity, BinarySensorEntity):
    """On when a reading leaves its range, the soil is dry, feeding is overdue or health is poor."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(self, journal: Journal, key: str) -> None:
        """Set the kind."""
        super().__init__(journal, key, "attention")

    def value(self, planting: dict[str, Any]) -> None:
        """List the reasons as well."""
        found = reasons(self.journal.hass, planting, self.today)
        self._attr_is_on = bool(found)
        self._attr_extra_state_attributes = {"reasons": found, "planting": self.key}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """One per running planting."""
    follow(
        hass,
        entry,
        async_add_entities,
        lambda journal, key: [AttentionSensor(journal, key)],
    )
