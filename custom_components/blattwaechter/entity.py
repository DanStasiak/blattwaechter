"""Entities: one device per running planting."""

from __future__ import annotations

from collections.abc import Callable
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .status import active
from .store import Journal

REFRESH = timedelta(seconds=30)


class PlantingEntity(Entity):
    """Something about one planting."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, journal: Journal, key: str, kind: str) -> None:
        """Name it after the plant and the planting."""
        self.journal, self.key = journal, key
        plant, planting = active(journal)[key]
        self._attr_translation_key = kind
        self._attr_unique_id = f"{key}.{kind}"
        self._attr_device_info = dr.DeviceInfo(
            identifiers={(DOMAIN, key)},
            name=f"{plant.get('name') or 'Plant'}: {planting.get('title') or 'Planting'}",
            manufacturer="Blattwächter",
            entry_type=dr.DeviceEntryType.SERVICE,
            configuration_url=f"homeassistant://{DOMAIN}",
        )
        self._read()

    def value(self, planting: dict[str, Any]) -> None:
        """Set the state from the planting."""
        raise NotImplementedError

    def _read(self) -> None:
        found = active(self.journal).get(self.key)
        self._attr_available = found is not None
        if found:
            self.today = dt_util.now().date()
            self.value(found[1])

    async def async_added_to_hass(self) -> None:
        """Follow the journal."""

        @callback
        def changed(collection: str, doc_id: str, _record: Any) -> None:
            if collection == "plants" and doc_id == self.key.partition(".")[0]:
                self._read()
                self.async_write_ha_state()

        @callback
        def tick(_now: Any) -> None:
            """Sensors and the calendar move on."""
            self._read()
            self.async_write_ha_state()

        self.async_on_remove(self.journal.listen(changed))
        self.async_on_remove(
            async_track_time_interval(self.hass, tick, REFRESH, cancel_on_shutdown=True)
        )


@callback
def follow(
    hass: HomeAssistant,
    entry: ConfigEntry,
    add: AddConfigEntryEntitiesCallback,
    make: Callable[[Journal, str], list[Entity]],
) -> None:
    """Add entities for new plantings, remove the device of finished ones."""
    journal: Journal = hass.data[DOMAIN]
    known: set[str] = set()

    @callback
    def sync(collection: str = "plants", *_: Any) -> None:
        if collection != "plants":
            return
        now = set(active(journal))
        if new := now - known:
            add([entity for key in sorted(new) for entity in make(journal, key)])
        known.clear()
        known.update(now)
        registry = dr.async_get(hass)
        for device in dr.async_entries_for_config_entry(registry, entry.entry_id):
            if not any(d == DOMAIN and key in now for d, key in device.identifiers):
                registry.async_remove_device(device.id)

    sync()
    entry.async_on_unload(journal.listen(sync))
