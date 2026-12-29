"""Tests against a real Home Assistant core."""

import asyncio
import io
import json
import os
import re
import tempfile
import threading
import time
import zipfile
from datetime import date, datetime, timedelta
from pathlib import Path
from unittest.mock import AsyncMock, patch
from zoneinfo import ZoneInfo

import pytest
from homeassistant.components.automation.config import AUTOMATION_BLUEPRINT_SCHEMA
from homeassistant.components.blueprint import Blueprint
from homeassistant.components.camera import Image
from homeassistant.components.recorder.models import StatisticMeanType
from homeassistant.components.recorder.statistics import async_import_statistics
from homeassistant.core import SupportsResponse
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.util import dt as dt_util
from homeassistant.util import yaml as yaml_util
from pytest_homeassistant_custom_component.common import (
    async_capture_events,
    async_fire_time_changed,
)
from pytest_homeassistant_custom_component.components.recorder.common import (
    async_wait_recording_done,
)

from custom_components.blattwaechter import api
from custom_components.blattwaechter.ai import async_daily, facts
from custom_components.blattwaechter.series import build, vpd_kpa
from custom_components.blattwaechter.status import growth
from custom_components.blattwaechter.store import JournalError

from .conftest import DOMAIN, JPEG


async def test_config_flow(hass):
    flow = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert flow["type"] == "form"
    done = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {"admin_only": True}
    )
    assert done["type"] == "create_entry"
    assert done["options"] == {"admin_only": True}
    await hass.async_block_till_done()
    assert hass.data["frontend_panels"][DOMAIN].require_admin is True
    again = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert again["type"] == "abort"
    opt = await hass.config_entries.options.async_init(done["result"].entry_id)
    await hass.config_entries.options.async_configure(opt["flow_id"], {"admin_only": False})
    await hass.async_block_till_done()
    assert hass.data["frontend_panels"][DOMAIN].require_admin is False


async def test_websocket_round_trip(hass, entry, hass_ws_client):
    ws = await hass_ws_client(hass)

    async def call(**msg):
        await ws.send_json_auto_id(msg)
        return await ws.receive_json()

    await ws.send_json_auto_id({"type": "blattwaechter/subscribe", "collection": "plants"})
    assert (await ws.receive_json())["success"]
    first = (await ws.receive_json())["event"]["all"]
    assert first["tomato"]["data"]["name"] == "Tomato"

    await ws.send_json_auto_id(
        {
            "type": "blattwaechter/write",
            "collection": "plants",
            "doc_id": "tomato",
            "data": {"inHand": 4},
            "merge": True,
            "if_version": 1,
        }
    )
    event = await ws.receive_json()
    assert event["event"]["record"]["data"] == {**first["tomato"]["data"], "inHand": 4}
    assert (await ws.receive_json())["result"] == {"version": 2}

    old = await call(
        type="blattwaechter/write",
        collection="plants",
        doc_id="tomato",
        data={"inHand": 9},
        merge=True,
        if_version=1,
    )
    assert old["error"]["code"] == "conflict"
    bad = await call(type="blattwaechter/write", collection="plants", doc_id="../x", data={})
    assert bad["error"]["code"] == "invalid_argument"
    gone = await call(
        type="blattwaechter/write", collection="plants", doc_id="nope", data={}, merge=True
    )
    assert gone["error"]["code"] == "not_found"


async def test_rights(hass, entry, hass_ws_client, hass_client, hass_read_only_access_token):
    ws = await hass_ws_client(hass, hass_read_only_access_token)
    await ws.send_json_auto_id({"type": "blattwaechter/info"})
    assert (await ws.receive_json())["result"]["can_write"] is False
    await ws.send_json_auto_id(
        {"type": "blattwaechter/delete", "collection": "plants", "doc_id": "tomato"}
    )
    assert (await ws.receive_json())["error"]["code"] == "unauthorized"
    client = await hass_client(hass_read_only_access_token)
    assert (await client.post("/api/blattwaechter/photo", data=JPEG)).status == 403
    assert (await client.get("/api/blattwaechter/export")).status == 403
    hass.data[DOMAIN].admin_only = True
    for msg in (
        {"type": "blattwaechter/get", "collection": "plants", "doc_id": "tomato"},
        {"type": "blattwaechter/subscribe", "collection": "plants"},
        {"type": "blattwaechter/series", "planting": "tomato.g1"},
    ):
        await ws.send_json_auto_id(msg)
        assert (await ws.receive_json())["error"]["code"] == "unauthorized"


async def _links(ws, *ids):
    await ws.send_json_auto_id({"type": "blattwaechter/sign_photos", "ids": list(ids)})
    return await ws.receive_json()


async def test_photo(hass, entry, hass_client, hass_client_no_auth, hass_ws_client):
    client, stranger = await hass_client(), await hass_client_no_auth()
    assert (await stranger.post("/api/blattwaechter/photo", data=JPEG)).status == 401
    assert (await client.post("/api/blattwaechter/photo", data=b"<svg/>")).status == 400
    photo = (await (await client.post("/api/blattwaechter/photo", data=JPEG)).json())["id"]
    other = hass.data[DOMAIN].save_blob(JPEG)
    # The address alone is not enough.
    assert (await stranger.get(f"/api/blattwaechter/photo/{photo}")).status == 401
    assert (await stranger.get(f"/api/blattwaechter/blob/{photo}")).status == 404
    ws = await hass_ws_client(hass)
    answer = (await _links(ws, photo))["result"]
    link = answer["urls"][photo]
    assert answer["expires_in"] == 86400
    got = await stranger.get(link)
    assert got.status == 200
    assert got.headers["Content-Type"] == "image/jpeg"
    assert await got.read() == JPEG
    # A link opens this one photo and nothing else.
    assert (await stranger.get(link.replace(photo, other))).status == 401
    assert (await stranger.get(link[:-3] + "abc")).status == 401
    assert (await client.get("/api/blattwaechter/photo/" + "0" * 32)).status == 404
    assert (await client.get("/api/blattwaechter/photo/..%2f..%2fsecrets")).status in (400, 404)
    for bad in ("0" * 31, photo + "/../../export", photo + "\n", 5):
        assert (await _links(ws, bad))["error"]["code"] == "invalid_format"


async def test_photo_link_ends(hass, entry, hass_client_no_auth, hass_ws_client):
    photo = hass.data[DOMAIN].save_blob(JPEG)
    stranger = await hass_client_no_auth()
    with patch.object(api, "PHOTO_LINK_LIFE", timedelta(seconds=-1)):
        link = (await _links(await hass_ws_client(hass), photo))["result"]["urls"][photo]
    assert (await stranger.get(link)).status == 401


async def test_photo_for_administrators_only(
    hass, entry, hass_client_no_auth, hass_ws_client, hass_read_only_access_token
):
    photo = hass.data[DOMAIN].save_blob(JPEG)
    stranger = await hass_client_no_auth()
    guest = await hass_ws_client(hass, hass_read_only_access_token)
    link = (await _links(guest, photo))["result"]["urls"][photo]
    assert (await stranger.get(link)).status == 200
    # A link that was made before the journal was closed stops working too.
    hass.data[DOMAIN].admin_only = True
    assert (await stranger.get(link)).status == 403
    assert (await _links(guest, photo))["error"]["code"] == "unauthorized"
    link = (await _links(await hass_ws_client(hass), photo))["result"]["urls"][photo]
    assert (await stranger.get(link)).status == 200


async def test_files_are_handled_outside_the_event_loop(hass, entry, hass_client):
    client, seen, make = await hass_client(), [], tempfile.TemporaryFile

    class Watched:
        def __init__(self):
            seen.append(("open", threading.current_thread() is threading.main_thread()))
            self._file = make()

        def __getattr__(self, name):
            return getattr(self._file, name)

        def close(self):
            seen.append(("close", threading.current_thread() is threading.main_thread()))
            self._file.close()

    with patch.object(api.tempfile, "TemporaryFile", Watched):
        saved = await (await client.get("/api/blattwaechter/export")).read()
        assert (await client.post("/api/blattwaechter/import", data=saved)).status == 200
        assert (await client.post("/api/blattwaechter/import", data=b"junk")).status == 400
    assert seen == [("open", False), ("close", False)] * 3


async def test_unused_photos_go_after_a_day(hass, entry):
    journal = hass.data[DOMAIN]
    used, unused, fresh = (journal.save_blob(JPEG) for _ in range(3))
    journal.write("plants", "tomato", {"photos": [{"id": used}]}, merge=True)
    for blob in (used, unused):
        os.utime(journal.blob_dir / blob, (time.time() - 90000,) * 2)
    assert await journal.async_clean_photos() == 1
    assert journal.blob_path(used)
    assert journal.blob_path(fresh)
    assert journal.blob_path(unused) is None


async def test_export_and_import(hass, entry, hass_client):
    client, journal = await hass_client(), hass.data[DOMAIN]
    photo = journal.save_blob(JPEG)
    journal.write("plants", "tomato", {"photos": [{"id": photo}]}, merge=True)
    saved = await (await client.get("/api/blattwaechter/export")).read()
    before = journal.get("plants", "tomato")["data"]
    journal.delete("plants", "tomato")
    (journal.blob_dir / photo).unlink()
    answer = await client.post("/api/blattwaechter/import", data=saved)
    assert await answer.json() == {
        "plants": 1,
        "plantings": 1,
        "equipment": 0,
        "photos": 1,
    }
    assert journal.get("plants", "tomato")["data"] == before
    assert journal.blob_path(photo)

    with zipfile.ZipFile(io.BytesIO(saved)) as archive:
        content = json.loads(archive.read("journal.json"))
    assert content["options"] == {"admin_only": False}
    box = io.BytesIO()
    with zipfile.ZipFile(box, "w") as archive:
        archive.writestr(
            "journal.json", json.dumps({**content, "options": {"admin_only": True}})
        )
    await client.post("/api/blattwaechter/import", data=box.getvalue())
    await hass.async_block_till_done()
    assert entry.options["admin_only"] is True
    assert hass.data[DOMAIN].admin_only is True
    assert hass.data[DOMAIN].get("plants", "tomato")["data"]["name"] == "Tomato"

    assert (await client.post("/api/blattwaechter/import", data=b"junk")).status == 400
    box = io.BytesIO()
    with zipfile.ZipFile(box, "w") as archive:
        archive.writestr(
            "journal.json",
            json.dumps({"app": DOMAIN, "docs": {"plants": {"../../x": {}}}}),
        )
    wrong = await client.post("/api/blattwaechter/import", data=box.getvalue())
    assert wrong.status == 400


async def test_survives_a_reload(hass, entry):
    hass.data[DOMAIN].write("equipment", "e1", {"name": "Lamp"})
    assert await hass.config_entries.async_reload(entry.entry_id)
    assert hass.data[DOMAIN].get("equipment", "e1")["data"]["name"] == "Lamp"
    assert hass.data[DOMAIN].get("plants", "tomato")["data"]["name"] == "Tomato"


async def test_limits(hass, entry):
    journal = hass.data[DOMAIN]
    with pytest.raises(JournalError):
        journal.write("plants", "big", {"x": "a" * 3_000_000})
    with pytest.raises(JournalError):
        journal.write("plants", "nan", {"x": float("nan")})


async def test_actions(hass, entry):
    async def do(name, **data):
        await hass.services.async_call(
            DOMAIN, name, {"planting": "tomato.g1", **data}, blocking=True
        )

    await do("add_entry", text="First flower", date="2027-06-01")
    await do("add_care", kind="feed", litres=2, ml_per_litre=3, product="Bio", date="2027-06-02")
    with patch(
        "custom_components.blattwaechter.async_get_image",
        return_value=Image("image/jpeg", JPEG),
    ):
        await do("take_photo", camera="camera.balcony", caption="Noon")
    await do("set_health", level="fair", text="Pale leaves", date="2027-06-03")
    plant = hass.data[DOMAIN].get("plants", "tomato")["data"]
    planting = plant["grows"][0]
    assert planting["health"] == {
        "level": "fair",
        "date": "2027-06-03",
        "by": "AI",
        "text": "Pale leaves",
    }
    assert planting["stages"]["grow"]["entries"] == [
        {"date": "2027-06-01", "text": "First flower"}
    ]
    assert planting["care"] == [
        {
            "date": "2027-06-02",
            "kind": "feed",
            "litres": 2.0,
            "product": "Bio",
            "mlPerL": 3.0,
            "ml": 6.0,
        }
    ]
    assert plant["photos"][0]["gid"] == "g1"
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(
            DOMAIN, "add_entry", {"planting": "tomato.zz", "text": "x"}, blocking=True
        )


async def test_ai_check(hass, entry, hass_ws_client, monkeypatch):
    ws = await hass_ws_client(hass)
    asked = []

    async def ask():
        await ws.send_json_auto_id(
            {"type": "blattwaechter/ai_check", "planting": "tomato.g1"}
        )
        return await ws.receive_json()

    def health():
        return hass.data[DOMAIN].get("plants", "tomato")["data"]["grows"][0].get("health")

    def plant(**more):
        hass.data[DOMAIN].write(
            "plants",
            "tomato",
            {"name": "Tomato", "grows": [{"gid": "g1", "title": "Balcony", **more}]},
        )

    assert (await ask())["error"]["code"] == "no_camera"
    plant(entities={"camera": "camera.balcony", "temp": "sensor.air"}, aiDaily=True)
    assert (await ask())["error"]["code"] == "no_ai"

    answers = [
        {"level": "fair", "reason": "Pale leaves.", "tip": "Look again tomorrow."},
        {"level": "splendid", "reason": "x"},
        {"level": "good", "reason": "Better."},
    ]

    async def fake(call):
        asked.append(call.data)
        return {"data": answers.pop(0)}

    hass.services.async_register(
        "ai_task", "generate_data", fake, supports_response=SupportsResponse.ONLY
    )
    hass.states.async_set("sensor.air", "21.5", {"unit_of_measurement": "°C"})
    assert (await ask())["error"]["code"] == "no_picture"
    monkeypatch.setattr(
        "custom_components.blattwaechter.ai.async_get_image",
        AsyncMock(return_value=Image("image/jpeg", JPEG)),
    )
    assert (await ask())["result"]["level"] == "fair"
    assert health()["tip"] == "Look again tomorrow."
    assert health()["by"] == "AI"
    assert "Air temperature: 21.5 °C" in asked[0]["instructions"]
    assert asked[0]["attachments"][0]["media_content_id"].endswith("camera.balcony")
    assert (await ask())["error"]["code"] == "ai_failed"
    assert health()["level"] == "fair"
    await async_daily(hass, hass.data[DOMAIN])
    assert health()["level"] == "good"
    assert "Last verdict" in asked[2]["instructions"]
    plant(entities={"camera": "camera.balcony"}, aiDaily=True, status="Harvested")
    await async_daily(hass, hass.data[DOMAIN])
    assert len(asked) == 3


async def test_series(hass, entry, hass_ws_client):
    now = dt_util.utcnow().replace(minute=0, second=0, microsecond=0)
    for name, unit, unit_class, value in (
        ("sensor.air", "°F", "temperature", 77.0),
        ("sensor.hum", "%", "unitless", 60.0),
    ):
        async_import_statistics(
            hass,
            {
                "mean_type": StatisticMeanType.ARITHMETIC,
                "has_sum": False,
                "name": None,
                "source": "recorder",
                "statistic_id": name,
                "unit_class": unit_class,
                "unit_of_measurement": unit,
            },
            [
                {"start": now - timedelta(hours=h), "mean": value, "min": value, "max": value}
                for h in range(1, 60)
            ],
        )
    await async_wait_recording_done(hass)
    day1 = (dt_util.now().date() - timedelta(days=5)).isoformat()
    hass.data[DOMAIN].write(
        "plants",
        "tomato",
        {
            "grows": [
                {
                    "gid": "g1",
                    "clock": {"day1": day1},
                    "entities": {
                        "temp": "sensor.air",
                        "hum": "sensor.hum",
                        "moist": "sensor.nothing",
                    },
                }
            ]
        },
    )
    ws = await hass_ws_client(hass)
    await ws.send_json_auto_id({"type": "blattwaechter/series", "planting": "tomato.g1"})
    doc = (await ws.receive_json())["result"]
    assert doc["daily"]["d0"] == day1
    assert doc["daily"]["n"] == 6
    assert doc["hourly"]["air"][-1] == 25.0
    assert doc["hourly"]["vpd"][-1] == pytest.approx(1.27, abs=0.01)
    assert doc["missing"] == ["sensor.nothing"]
    assert set(doc["hourly"]["night"]) == {0, 1}


def test_build_over_clock_change():
    """The day with 25 hours still ends up on the right local dates."""
    tz = ZoneInfo("Europe/Berlin")
    now = datetime(2026, 10, 27, 12, tzinfo=tz)
    begin = int(datetime(2026, 10, 24, tzinfo=tz).timestamp())
    rows = {
        "light": {
            h: {"mean": 1000.0, "min": None, "max": None}
            for h in range(begin, int(now.timestamp()), 3600)
        }
    }
    doc = build(rows, date(2026, 10, 24), now)
    assert doc["daily"]["light"] == [24.0, 25.0, 24.0, 12.0]


def test_vpd():
    assert vpd_kpa(25, 60) == pytest.approx(1.267, abs=0.01)
    assert vpd_kpa(25, 100) == 0


async def test_entities(hass, entry, hass_client):
    journal = hass.data[DOMAIN]
    today = dt_util.now().date()

    async def plant(**more):
        journal.write(
            "plants",
            "tomato",
            {"name": "Tomato", "grows": [{"gid": "g1", "title": "Balcony", **more}]},
        )
        await hass.async_block_till_done()

    hass.states.async_set("sensor.air", "31", {"unit_of_measurement": "°C"})
    hass.states.async_set("sensor.soil", "12")
    await plant(
        clock={"day1": (today - timedelta(days=4)).isoformat()},
        entities={"temp": "sensor.air", "moist": "sensor.soil", "waterLine": 20},
        ranges={"temp": {"lo": 20, "hi": 28}},
        carePlan={"everyDays": 7},
        care=[{"kind": "feed", "date": (today - timedelta(days=9)).isoformat()}],
        health={"level": "fair", "date": today.isoformat(), "by": "AI", "text": "Pale."},
    )
    health = hass.states.get("sensor.tomato_balcony_health")
    assert health.state == "fair"
    assert health.attributes["reason"] == "Pale."
    assert hass.states.get("sensor.tomato_balcony_day").state == "5"
    attention = hass.states.get("binary_sensor.tomato_balcony_attention")
    assert attention.state == "on"
    assert attention.attributes["reasons"] == ["temp_high", "soil_dry", "feed_overdue"]

    client = await hass_client()
    page = await client.get(f"/api/diagnostics/config_entry/{entry.entry_id}")
    if page.status == 200:
        assert "Pale" not in await page.text()

    old = (today - timedelta(days=5)).isoformat()
    await plant(health={"level": "poor", "date": old, "by": "AI", "text": ""})
    assert hass.states.get("sensor.tomato_balcony_health").state == "unknown"
    assert hass.states.get("binary_sensor.tomato_balcony_attention").state == "off"

    journal.write(
        "plants",
        "basil",
        {"name": "Basil", "grows": [{"gid": "g1", "title": "Pot"}]},
    )
    await hass.async_block_till_done()
    assert hass.states.get("sensor.basil_pot_health")
    await plant(status="Harvested")
    assert hass.states.get("sensor.tomato_balcony_health") is None
    assert await hass.config_entries.async_unload(entry.entry_id)


async def test_diagnostics(hass, entry):
    from custom_components.blattwaechter.diagnostics import (
        async_get_config_entry_diagnostics,
    )

    data = await async_get_config_entry_diagnostics(hass, entry)
    assert data["varieties"] == 1
    assert data["running"][0]["attention"] == []
    assert "Tomato" not in json.dumps(data)


def test_translations_match():
    root = Path(__file__).parents[1] / "custom_components" / DOMAIN

    def keys(node, path=""):
        if not isinstance(node, dict):
            return {path}
        return {k for name, sub in node.items() for k in keys(sub, f"{path}.{name}")}

    english = json.loads((root / "strings.json").read_text())
    for language in ("en", "de"):
        other = json.loads((root / "translations" / f"{language}.json").read_text())
        assert keys(other) == keys(english)
    version = json.loads((root / "manifest.json").read_text())["version"]
    changelog = (root.parents[1] / "CHANGELOG.md").read_text()
    assert f"## {version}\n" in changelog
    # The page and its helper must come from the same version, or a browser mixes old and new.
    assert f'src="host.js?v={version}"' in (root / "frontend/app.html").read_text()


async def test_blueprints(hass):
    folder = Path(__file__).parents[1] / "blueprints/automation" / DOMAIN
    files = sorted(folder.glob("*.yaml"))
    assert len(files) == 3
    for file in files:
        blueprint = Blueprint(
            yaml_util.load_yaml(str(file)),
            expected_domain="automation",
            schema=AUTOMATION_BLUEPRINT_SCHEMA,
        )
        assert blueprint.metadata["source_url"].endswith(file.name)
        assert blueprint.validate() is None


async def _plant(hass, **more):
    hass.data[DOMAIN].write(
        "plants",
        "tomato",
        {"name": "Tomato", "grows": [{"gid": "g1", "title": "Balcony", **more}]},
    )
    await hass.async_block_till_done()
    return hass.states.get("binary_sensor.tomato_balcony_attention")


def _zone(hass, **more):
    hass.states.async_set(
        "binary_sensor.pot_attention",
        "on",
        {
            "guardian": "wasserwaechter",
            "planting": "tomato.g1",
            "zone": "pot",
            "zone_name": "Pot",
            "reasons": ["dry", "tank_empty"],
            "level": "poor",
            "dry_probe": "sensor.soil",
            **more,
        },
    )


async def test_one_alert_for_dry_soil(hass, entry):
    hass.states.async_set("sensor.soil", "12")
    use = {"entities": {"moist": "sensor.soil", "waterLine": 20}}
    assert (await _plant(hass, **use)).attributes["reasons"] == ["soil_dry"]
    _zone(hass)
    attention = await _plant(hass, **use)
    assert attention.state == "off"
    assert attention.attributes["water"][0]["reasons"] == ["dry", "tank_empty"]
    # Another probe, another plant, or Wasserwächter is gone: warn as before.
    _zone(hass, dry_probe="sensor.other")
    assert (await _plant(hass, **use)).state == "on"
    _zone(hass, planting="basil.g1")
    assert (await _plant(hass, **use)).state == "on"
    _zone(hass)
    hass.states.async_set("binary_sensor.pot_attention", "unavailable")
    attention = await _plant(hass, **use)
    assert attention.state == "on"
    assert attention.attributes["water"] == []


async def test_drying_guard(hass, entry):
    hass.states.async_set("sensor.hang", "68")
    hass.states.async_set("sensor.soil", "3")
    use = {"entities": {"dhum": "sensor.hang", "moist": "sensor.soil", "waterLine": 20}}
    assert (await _plant(hass, **use)).attributes["reasons"] == ["soil_dry"]
    attention = await _plant(hass, status="Drying", **use)
    assert attention.attributes["reasons"] == ["drying_humid"]
    assert attention.attributes["drying"]["limit"] == 65
    attention = await _plant(hass, status="Drying", ranges={"dhum": {"hi": 70}}, **use)
    assert attention.state == "off"
    # Without a sensor of its own the room of Luftwächter helps.
    hass.states.async_set(
        "sensor.cellar_air",
        "good",
        {
            "guardian": "luftwaechter",
            "room": "cellar",
            "room_name": "Cellar",
            "humidity": 72,
            "headline": "Open the window",
        },
    )
    attention = await _plant(hass, status="Drying", dryRoom="cellar")
    assert attention.attributes["reasons"] == ["drying_humid"]
    assert attention.attributes["drying"]["advice"] == "Open the window"
    assert (await _plant(hass, status="Drying")).attributes["drying"] is None


async def test_phase_event(hass, entry):
    seen = async_capture_events(hass, "blattwaechter_phase_changed")
    assert (await _plant(hass, status="Growing")).attributes["phase"] == "growing"
    await _plant(hass, status="Harvested")
    await _plant(hass, status="Drying")
    await _plant(hass, status="Finished")
    assert [e.data["to"] for e in seen] == ["harvested", "drying", "finished"]
    assert seen[0].data == {"planting": "tomato.g1", "from": "growing", "to": "harvested"}
    hass.data[DOMAIN].delete("plants", "tomato")
    await _plant(hass)
    assert len(seen) == 3


async def test_too_wet(hass, entry):
    today = dt_util.now().date().isoformat()
    ill = {"health": {"level": "fair", "date": today, "by": "me", "text": "Droops"}}
    _zone(hass, reasons=[], wet_hours=30)
    assert (await _plant(hass, **ill)).attributes["reasons"] == ["too_wet"]
    good = {"health": {**ill["health"], "level": "good"}}
    assert (await _plant(hass, **good)).attributes["reasons"] == []
    assert (await _plant(hass, status="Drying", **ill)).attributes["reasons"] == []
    _zone(hass, reasons=[], wet_hours=5)
    assert (await _plant(hass, **ill)).attributes["reasons"] == []


async def test_ai_knows_water_and_air(hass, entry):
    from homeassistant.helpers import area_registry as ar
    from homeassistant.helpers import entity_registry as er

    office = ar.async_get(hass).async_create("Secret Office")
    probe = er.async_get(hass).async_get_or_create("sensor", "test", "soil")
    er.async_get(hass).async_update_entity(probe.entity_id, area_id=office.id)
    hass.states.async_set(probe.entity_id, "40")
    hass.states.async_set(
        "sensor.air",
        "good",
        {"guardian": "luftwaechter", "room": office.id, "room_name": "Secret Office", "humidity": 48, "co2": 900},
    )
    row = {"start": "2026-12-25T06:00:00+00:00", "presses": 2, "minutes": 0, "litres": 0.1, "before": 20, "after": 47}
    _zone(hass, wet_hours=3, last_waterings=[row])
    attention = await _plant(hass, entities={"moist": probe.entity_id})
    assert attention.attributes["room"] == office.id
    # A room you choose counts more than the sensors, but not for a harvest that hangs elsewhere.
    tent = ar.async_get(hass).async_create("Tent").id
    use = {"entities": {"moist": probe.entity_id}, "room": tent}
    assert (await _plant(hass, **use)).attributes["room"] == tent
    assert (await _plant(hass, room=tent)).attributes["room"] == tent
    assert (await _plant(hass, status="Drying", dryRoom=office.id, **use)).attributes["room"] == office.id
    assert (await _plant(hass, status="Drying", **use)).attributes["room"] is None
    assert (await _plant(hass, **{**use, "room": "gone"})).attributes["room"] == office.id
    attention = await _plant(hass, entities={"moist": probe.entity_id})
    assert "last_waterings" not in attention.attributes["water"][0]
    plant = hass.data[DOMAIN].get("plants", "tomato")["data"]
    text = facts(hass, "tomato.g1", plant, plant["grows"][0], dt_util.now().date())
    assert "Watered 2026-12-25T06:00: 2 portions, 0.1 L, soil 20 -> 47 %" in text
    assert "Soil at its wet limit for 3 hours" in text
    assert "Watering warnings: dry, tank_empty" in text
    assert "The room around the plant: humidity 48 %, CO2 900 ppm" in text
    assert "Secret" not in text


async def test_tells_its_dry_limit(hass, entry):
    assert (await _plant(hass, entities={"waterLine": 20})).attributes["water_line"] == 20
    _zone(hass, start=35, dry_at="2026-12-28T10:00:00+00:00")
    attention = await _plant(hass)
    assert attention.attributes["water_line"] is None
    assert attention.attributes["water"][0]["start"] == 35
    assert attention.attributes["water"][0]["dry_at"] == "2026-12-28T10:00:00+00:00"


def _daily(hass, answers, **more):
    """A planting with the daily check on, and an AI that gives these answers."""
    hass.data[DOMAIN].write(
        "plants",
        "tomato",
        {
            "name": "Tomato",
            "grows": [
                {
                    "gid": "g1",
                    "aiDaily": True,
                    "entities": {"camera": "camera.balcony"},
                    **more,
                }
            ],
        },
    )
    asked = []

    async def fake(call):
        asked.append(call.data["instructions"])
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return {"data": answer}

    hass.services.async_register(
        "ai_task", "generate_data", fake, supports_response=SupportsResponse.ONLY
    )
    return asked


def _grow(hass):
    plant = hass.data[DOMAIN].get("plants", "tomato")["data"]
    return plant["grows"][0], plant.get("photos") or []


PICTURE = "custom_components.blattwaechter.ai.async_get_image"


async def test_daily_check_writes_the_log(hass, entry):
    good = {"level": "good", "reason": "Green and upright.", "tip": "Turn the pot."}
    asked = _daily(
        hass,
        [good, good, good],
        stages={"grow": {"entries": [{"date": "2027-01-01", "text": "Repotted"}]}},
    )
    with patch(PICTURE, return_value=Image("image/jpeg", JPEG)):
        await async_daily(hass, hass.data[DOMAIN])
        await async_daily(hass, hass.data[DOMAIN])
    planting, photos = _grow(hass)
    today = dt_util.now().date().isoformat()
    assert planting["stages"]["grow"]["entries"][1:] == [
        {"date": today, "text": "Green and upright. Turn the pot.", "by": "AI"}
    ]
    assert [(p["date"], p["stage"], p["by"]) for p in photos] == [(today, "grow", "AI")]
    assert hass.data[DOMAIN].blob_path(photos[0]["id"]).read_bytes() == JPEG
    # The AI reads the notes of the gardener, not its own words again.
    assert "Repotted" in asked[1]
    assert f"Log {today}" not in asked[1]
    # Switched off: only the verdict.
    _daily(hass, [good], aiLog=False)
    with patch(PICTURE, return_value=Image("image/jpeg", JPEG)):
        await async_daily(hass, hass.data[DOMAIN])
    planting, photos = _grow(hass)
    assert planting["health"]["level"] == "good"
    assert "stages" not in planting
    assert not photos


async def test_daily_check_in_the_drying_stage(hass, entry):
    _daily(hass, [{"level": "good", "reason": "Dry and clean."}], status="Drying")
    with patch(PICTURE, return_value=Image("image/jpeg", JPEG)):
        await async_daily(hass, hass.data[DOMAIN])
    planting, photos = _grow(hass)
    assert planting["stages"]["dry"]["entries"][0]["text"] == "Dry and clean."
    assert photos[0]["stage"] == "dry"


async def test_camera_without_a_picture(hass, entry):
    good = {"level": "good", "reason": "Fine."}
    asked = _daily(hass, [good, good])
    dead = HomeAssistantError("Unable to get image")

    def why():
        ids = [s.entity_id for s in hass.states.async_all("binary_sensor")]
        return hass.states.get(ids[0]).attributes["reasons"]

    with patch("custom_components.blattwaechter.ai.RETRY_AFTER", 0):
        with patch(PICTURE, side_effect=dead) as camera:
            await async_daily(hass, hass.data[DOMAIN])
        assert camera.call_count == 3
        assert not asked
        fault = _grow(hass)[0]["aiFault"]
        today = dt_util.now().date().isoformat()
        assert fault == {"code": "no_picture", "since": today, "date": today}
        await hass.async_block_till_done()
        assert why() == ["no_picture"]
        # The first day stays, however long it lasts.
        planting = {**_grow(hass)[0], "aiFault": {**fault, "since": "2026-12-20"}}
        hass.data[DOMAIN].write("plants", "tomato", {"grows": [planting]}, merge=True)
        with patch(PICTURE, return_value=Image("image/jpeg", b"")):
            await async_daily(hass, hass.data[DOMAIN])
        assert _grow(hass)[0]["aiFault"]["since"] == "2026-12-20"
        # It stumbled once and then worked: no fault, and the old one is gone.
        with patch(PICTURE, side_effect=[dead, Image("image/jpeg", JPEG)]):
            await async_daily(hass, hass.data[DOMAIN])
    assert "aiFault" not in _grow(hass)[0]
    await hass.async_block_till_done()
    assert why() == []


async def test_ai_without_an_answer(hass, entry):
    _daily(hass, [HomeAssistantError("busy")] * 3)
    with (
        patch("custom_components.blattwaechter.ai.RETRY_AFTER", 0),
        patch(PICTURE, return_value=Image("image/jpeg", JPEG)),
    ):
        await async_daily(hass, hass.data[DOMAIN])
    planting, photos = _grow(hass)
    assert planting["aiFault"]["code"] == "ai_failed"
    assert not photos


async def test_a_waiting_check_does_not_hold_up_a_stop(hass, entry, freezer):
    _daily(hass, [])
    with patch(PICTURE, side_effect=HomeAssistantError("x")) as camera:
        now = dt_util.now().replace(hour=12, minute=5, second=0, microsecond=0)
        now += timedelta(days=1, seconds=1)
        freezer.move_to(now)
        async_fire_time_changed(hass, now)
        for _ in range(5):
            await asyncio.sleep(0)
        assert camera.call_count == 1
        assert await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()


async def test_card_data(hass, entry, hass_ws_client):
    """The card gets the running plantings in short, and again after a change."""
    journal = hass.data[DOMAIN]
    grow = {
        "gid": "g1", "title": "Balcony", "status": "Growing",
        "entities": {"moist": "sensor.soil"}, "clock": {"day1": "2026-11-01"},
        "care": [
            {"kind": "feed", "date": "2026-12-01", "litres": 1},
            {"kind": "water", "date": "2026-12-09", "litres": 2},
            {"kind": "feed", "date": "2026-12-08", "litres": 2},
        ],
        "entries": [{"date": "2026-12-01", "text": "old"}, "broken"],
        "stages": {"grow": {"entries": [{"date": "2026-12-05", "text": "x" * 900}]}},
        "weights": {"rows": []},
    }  # fmt: skip
    photos = [
        {"kind": "grow", "gid": "g1", "date": "2026-12-02", "id": "b" * 32},
        {"kind": "grow", "gid": "g2", "date": "2026-12-09", "id": "c" * 32},
        {"kind": "pack", "date": "2026-12-10", "id": "d" * 32},
    ]
    words = [{"en": "Balcony", "de": "Balkon"}, {"en": "unused", "de": "egal"}]
    done = {"gid": "g2", "title": "Over", "status": "Finished"}
    journal.write(
        "plants",
        "tomato",
        {"name": "Tomato", "grows": [grow, done], "photos": photos, "tr": words},
    )
    ws = await hass_ws_client(hass)
    await ws.send_json_auto_id({"type": "blattwaechter/plantings"})
    assert (await ws.receive_json())["success"]
    (item,) = (await ws.receive_json())["event"]["plantings"]
    assert (item["key"], item["name"], item["phase"]) == ("tomato.g1", "Tomato", "growing")
    assert item["feed"]["date"] == "2026-12-08"
    assert item["photo"]["id"] == "b" * 32
    assert item["entry"]["date"] == "2026-12-05"
    assert len(item["entry"]["text"]) == 600
    assert item["words"] == {"Balcony": {"de": "Balkon"}}
    assert not {"weights", "entries", "care", "stages"} & set(item)
    journal.write("equipment", "lamp", {"name": "Lamp"})
    journal.delete("plants", "tomato")
    assert (await ws.receive_json())["event"]["plantings"] == []


def test_growth_stage():
    """What the owner chose comes first, then the harvest, the photo, the words, the dates."""
    today = date(2026, 12, 27)

    def stage(status="Growing", **more):
        return growth({"status": status, **more}, today)

    def phases(name, **more):
        old = {"name": "Seedling", "from": "2026-10-01", "to": "2026-10-20"}
        return {"phases": [old, {"name": name, "from": "2026-10-21"}], **more}

    assert stage() == "young"
    assert stage(clock={"day1": "2026-12-20"}) == "seedling"
    assert stage(clock=phases("Re-veg 18/6", day1="2026-10-01")) == "young"
    assert stage(clock=phases("Stretch")) == "stretch"
    assert stage(clock=phases("Fruiting")) == "bud"
    assert stage("Already growing") == "young"
    assert stage("Flowering") == "flower"
    assert stage(clock={"flower": "2026-12-20"}) == "flower"
    assert stage(clock={"flower": "2026-11-20"}) == "bud"
    assert stage(clock={"harvest": {"from": "2026-12-27"}}) == "ripe"
    seen = {"stage": "stretch", "date": "2026-12-26"}
    assert stage(growthAi=seen) == "stretch"
    assert stage(growthAi={**seen, "date": "2026-12-01"}) == "young"
    assert stage(growthAi={**seen, "stage": "tree"}, clock="broken") == "young"
    assert stage(growthAi=seen, growth="flower") == "flower"
    assert stage("Drying", growth="flower") is None


async def test_ai_tells_the_growth_stage(hass, entry):
    _daily(hass, [{"level": "good", "reason": "Fine", "stage": "flower"}])
    with patch(PICTURE, return_value=Image("image/jpeg", JPEG)):
        await async_daily(hass, hass.data[DOMAIN])
    planting, _ = _grow(hass)
    assert planting["growthAi"]["stage"] == "flower"
    await hass.async_block_till_done()
    found = [s for s in hass.states.async_all() if "growth" in s.attributes]
    assert [s.attributes["growth"] for s in found] == ["flower"]


async def test_card_data_needs_rights(
    hass, entry, hass_ws_client, hass_read_only_access_token
):
    hass.data[DOMAIN].admin_only = True
    ws = await hass_ws_client(hass, hass_read_only_access_token)
    await ws.send_json_auto_id({"type": "blattwaechter/plantings"})
    assert (await ws.receive_json())["error"]["code"] == "unauthorized"


def test_card_is_complete():
    """The card has every text in both languages and is offered to the dashboards."""
    folder = Path(__file__).parents[1] / "custom_components" / DOMAIN
    card = (folder / "frontend/card.js").read_text()
    assert "card.js?v={VERSION}" in (folder / "__init__.py").read_text()
    assert "export { FAM, PHOTOS }" in (folder / "frontend/panel.js").read_text()
    texts = card.split("const T = {", 1)[1].split("\n};", 1)[0]
    pairs = dict(re.findall(r'(\w+): \["[^"]*", "([^"]*)"\]', texts))
    assert all(pairs.values())
    used = set(re.findall(r'this\.t\("(\w+)"', card))
    assert used - set(pairs) - {"c_", "r_"} == set()


def test_help_is_translated():
    """Every line of the help in the app exists in German too."""
    page = Path(__file__).parents[1] / "custom_components" / DOMAIN / "frontend/app.html"
    text = page.read_text()
    known = set(re.findall(r'^\s+"((?:[^"\\]|\\.)+)": "', text, re.M))
    for name in ("HOW", "HELP"):
        block = text.split(f"  var {name} = [\n", 1)[1].split("]];", 1)[0]
        lines = [s for s in re.findall(r'"([^"]*)"', block) if " " in s]
        assert len(lines) > 10
        assert [line for line in lines if line not in known] == []


def _shared_block(folder: Path) -> str:
    text = (folder / "panel.js").read_text()
    return text.split("/* family:start", 1)[1].split("/* family:end */", 1)[0]


def test_shared_look():
    """The bar and the look of the three guardians: the parts it needs are all there."""
    folder = Path(__file__).parents[1] / "custom_components" / DOMAIN / "frontend"
    block = _shared_block(folder)
    for app in ("blattwaechter", "wasserwaechter", "luftwaechter"):
        assert f"[data-app={app}]" in block
    for font in ("figtree", "gabarito"):
        assert (folder / "fonts" / f"{font}-latin.woff2").is_file()
        assert (folder / "fonts" / f"{font}-OFL.txt").is_file()
    for mood in ("good", "fair", "poor", "unknown", "neutral"):
        assert (folder / "mascot" / f"{mood}.svg").is_file()
