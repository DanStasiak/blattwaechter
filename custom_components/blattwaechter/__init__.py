"""Blattwächter: the AI co-grower for Home Assistant."""

from __future__ import annotations

from collections.abc import Callable
from datetime import timedelta
from pathlib import Path

import voluptuous as vol
from homeassistant.components import frontend, panel_custom
from homeassistant.components.camera import async_get_image
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_FINAL_WRITE, Platform
from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
    callback,
)
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.event import (
    async_track_time_change,
    async_track_time_interval,
)
from homeassistant.helpers.service import async_register_admin_service
from homeassistant.helpers.typing import ConfigType
from homeassistant.util import dt as dt_util

from . import ai
from . import journal as actions
from .api import async_register
from .const import (
    AI_CHECK_AT,
    CONF_ADMIN_ONLY,
    DOMAIN,
    EVENT_PHASE,
    URL_STATIC,
    VERSION,
)
from .status import phases
from .store import Journal, JournalError

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

PLATFORMS = [Platform.BINARY_SENSOR, Platform.SENSOR]

_BASE = {
    vol.Required("planting"): cv.string,
    vol.Optional("date"): cv.date,
}
_LITRES = vol.All(vol.Coerce(float), vol.Range(min=0, max=1000))
SCHEMA_ENTRY = vol.Schema(
    {
        **_BASE,
        vol.Required("text"): cv.string,
        vol.Optional("stage", default="grow"): vol.In(actions.STAGES),
    }
)
SCHEMA_CARE = vol.Schema(
    {
        **_BASE,
        vol.Required("kind"): vol.In(("water", "feed")),
        vol.Required("litres"): _LITRES,
        vol.Optional("product"): cv.string,
        vol.Optional("ml_per_litre"): vol.All(
            vol.Coerce(float), vol.Range(min=0, max=100)
        ),
        vol.Optional("ph"): vol.All(vol.Coerce(float), vol.Range(min=0, max=14)),
        vol.Optional("note"): cv.string,
    }
)
SCHEMA_HEALTH = vol.Schema(
    {
        **_BASE,
        vol.Required("level"): vol.In(actions.HEALTH),
        vol.Optional("text", default=""): cv.string,
        vol.Optional("tip", default=""): cv.string,
        vol.Optional("judged_by", default="ai"): vol.In(("ai", "person")),
    }
)
SCHEMA_AI = vol.Schema({vol.Required("planting"): cv.string})
SCHEMA_PHOTO = vol.Schema(
    {
        **_BASE,
        vol.Required("camera"): cv.entity_domain("camera"),
        vol.Optional("caption", default=""): cv.string,
        vol.Optional("stage", default="grow"): vol.In(actions.STAGES),
    }
)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the parts that stay for the whole run."""
    async_register(hass)
    await hass.http.async_register_static_paths(
        [StaticPathConfig(URL_STATIC, str(Path(__file__).parent / "frontend"), False)]
    )
    # The card for dashboards. It loads the shared look only where a card is shown.
    frontend.add_extra_js_url(hass, f"{URL_STATIC}/card.js?v={VERSION}")

    def loaded() -> Journal:
        if (journal := hass.data.get(DOMAIN)) is None:
            raise ServiceValidationError("Blattwächter is not set up")
        return journal

    def day(call: ServiceCall) -> str:
        return (call.data.get("date") or dt_util.now().date()).isoformat()

    async def add_entry(call: ServiceCall) -> None:
        try:
            actions.add_entry(
                loaded(),
                call.data["planting"],
                date=day(call),
                text=call.data["text"],
                stage=call.data["stage"],
            )
        except JournalError as err:
            raise ServiceValidationError(str(err)) from err

    async def add_care(call: ServiceCall) -> None:
        row = {
            "date": day(call),
            "kind": call.data["kind"],
            "litres": call.data["litres"],
        }
        for source, target in (
            ("product", "product"),
            ("ml_per_litre", "mlPerL"),
            ("ph", "ph"),
            ("note", "note"),
        ):
            if source in call.data:
                row[target] = call.data[source]
        try:
            actions.add_care(loaded(), call.data["planting"], row)
        except JournalError as err:
            raise ServiceValidationError(str(err)) from err

    async def set_health(call: ServiceCall) -> None:
        try:
            actions.set_health(
                loaded(),
                call.data["planting"],
                date=day(call),
                level=call.data["level"],
                text=call.data["text"],
                tip=call.data["tip"],
                by="AI" if call.data["judged_by"] == "ai" else "me",
            )
        except JournalError as err:
            raise ServiceValidationError(str(err)) from err

    async def ai_check(call: ServiceCall) -> ServiceResponse:
        try:
            verdict = await ai.async_check(hass, loaded(), call.data["planting"])
        except JournalError as err:
            raise HomeAssistantError(str(err)) from err
        return verdict if call.return_response else None

    async def take_photo(call: ServiceCall) -> None:
        journal = loaded()
        try:
            actions.find_planting(journal, call.data["planting"])
            image = await async_get_image(hass, call.data["camera"], timeout=20)
            blob_id = await hass.async_add_executor_job(
                journal.save_blob, image.content
            )
            actions.add_photo(
                journal,
                call.data["planting"],
                blob_id,
                date=day(call),
                caption=call.data["caption"],
                stage=call.data["stage"],
            )
        except JournalError as err:
            raise HomeAssistantError(str(err)) from err

    async_register_admin_service(hass, DOMAIN, "add_entry", add_entry, SCHEMA_ENTRY)
    async_register_admin_service(hass, DOMAIN, "add_care", add_care, SCHEMA_CARE)
    async_register_admin_service(hass, DOMAIN, "set_health", set_health, SCHEMA_HEALTH)
    async_register_admin_service(
        hass,
        DOMAIN,
        "ai_check",
        ai_check,
        SCHEMA_AI,
        supports_response=SupportsResponse.OPTIONAL,
    )
    async_register_admin_service(hass, DOMAIN, "take_photo", take_photo, SCHEMA_PHOTO)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Load the journal and show the panel."""
    journal = Journal(hass)
    await journal.async_load()
    journal.admin_only = entry.options.get(CONF_ADMIN_ONLY, False)
    hass.data[DOMAIN] = journal

    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=DOMAIN,
        webcomponent_name="blattwaechter-panel",
        sidebar_title="Blattwächter",
        sidebar_icon="mdi:sprout",
        module_url=f"{URL_STATIC}/panel.js?v={VERSION}",
        embed_iframe=False,
        require_admin=journal.admin_only,
        config={"version": VERSION},
    )

    async def final_write(_event: object) -> None:
        await journal.async_flush()

    entry.async_on_unload(
        hass.bus.async_listen_once(EVENT_HOMEASSISTANT_FINAL_WRITE, final_write)
    )
    entry.async_on_unload(
        async_track_time_interval(
            hass,
            journal.async_clean_photos,
            timedelta(days=1),
            cancel_on_shutdown=True,
        )
    )

    @callback
    def daily_check(_now: object) -> None:
        # In the background: it may wait for a second try and must not hold up a restart.
        entry.async_create_background_task(
            hass, ai.async_daily(hass, journal), "blattwaechter daily check"
        )

    entry.async_on_unload(
        async_track_time_change(
            hass, daily_check, hour=AI_CHECK_AT[0], minute=AI_CHECK_AT[1], second=0
        )
    )
    entry.async_on_unload(_announce_phases(hass, journal))
    entry.async_on_unload(entry.add_update_listener(_options_changed))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


@callback
def _announce_phases(hass: HomeAssistant, journal: Journal) -> Callable[[], None]:
    """Fire an event when a planting is harvested, dries, is stored or ends."""
    known = {
        key: stage
        for plant_id in journal.all("plants")
        for key, stage in phases(journal, plant_id).items()
    }

    @callback
    def changed(collection: str, doc_id: str, _record: object) -> None:
        if collection != "plants":
            return
        now = phases(journal, doc_id)
        for key in [k for k in known if k.partition(".")[0] == doc_id]:
            if key not in now:
                del known[key]
        for key, stage in now.items():
            old = known.get(key)
            known[key] = stage
            if old is not None and old != stage:
                hass.bus.async_fire(
                    EVENT_PHASE, {"planting": key, "from": old, "to": stage}
                )

    return journal.listen(changed)


async def _options_changed(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Take the panel away. The journal stays on disk."""
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    frontend.async_remove_panel(hass, DOMAIN)
    if journal := hass.data.pop(DOMAIN, None):
        await journal.async_flush()
    return True
