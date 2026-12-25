"""Shared test set-up."""

import pytest
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

DOMAIN = "blattwaechter"
JPEG = b"\xff\xd8\xff\xe0" + b"0" * 64


@pytest.fixture(autouse=True)
def _custom(recorder_mock, enable_custom_integrations):
    """Allow the integration to load."""


@pytest.fixture
async def entry(hass, tmp_path):
    """A running journal with one plant."""
    hass.config.config_dir = str(tmp_path)
    assert await async_setup_component(hass, "http", {})
    item = MockConfigEntry(domain=DOMAIN, options={"admin_only": False})
    item.add_to_hass(hass)
    assert await hass.config_entries.async_setup(item.entry_id)
    await hass.async_block_till_done()
    hass.data[DOMAIN].write(
        "plants", "tomato", {"name": "Tomato", "grows": [{"gid": "g1", "title": "Balcony"}]}
    )
    return item
