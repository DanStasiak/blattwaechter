"""Health and age of each running planting."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .entity import PlantingEntity, follow
from .status import day_count, health
from .store import Journal

PARALLEL_UPDATES = 0


class HealthSensor(PlantingEntity, SensorEntity):
    """The verdict the guardian shows."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ["good", "fair", "poor"]

    def __init__(self, journal: Journal, key: str) -> None:
        """Set the kind."""
        super().__init__(journal, key, "health")

    def value(self, planting: dict[str, Any]) -> None:
        """Unknown when there is no verdict or it is too old."""
        verdict = health(planting, self.today) or {}
        self._attr_native_value = verdict.get("level")
        self._attr_extra_state_attributes = {
            "reason": verdict.get("text") or None,
            "next_step": verdict.get("tip") or None,
            "judged_by": {"AI": "ai", "me": "person"}.get(str(verdict.get("by"))),
            "judged_on": verdict.get("date"),
            "planting": self.key,
        }


class DaySensor(PlantingEntity, SensorEntity):
    """How many days the planting is old."""

    _attr_native_unit_of_measurement = UnitOfTime.DAYS

    def __init__(self, journal: Journal, key: str) -> None:
        """Set the kind."""
        super().__init__(journal, key, "day")

    def value(self, planting: dict[str, Any]) -> None:
        """Day 1 is the first day."""
        self._attr_native_value = day_count(planting, self.today)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """One pair per running planting."""
    follow(
        hass,
        entry,
        async_add_entities,
        lambda journal, key: [HealthSensor(journal, key), DaySensor(journal, key)],
    )
