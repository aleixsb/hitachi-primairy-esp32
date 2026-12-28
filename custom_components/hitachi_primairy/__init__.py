"""Connect the Hitachi PRIMAIRY monitor to ESPHome and load its dashboard card."""

from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url, remove_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import CARD_PATH, DOMAIN

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
PLATFORMS = (Platform.SENSOR,)


async def _async_card_url(hass: HomeAssistant) -> str:
    """Use a new module URL after each release."""
    integration = await async_get_integration(hass, DOMAIN)
    return f"/{DOMAIN}/{integration.version}/primairy-card.js"


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the bundled dashboard module."""
    card_file = Path(__file__).parent / "www" / "primairy-card.js"
    await hass.http.async_register_static_paths(
        [
            StaticPathConfig(CARD_PATH, str(card_file), False),
            StaticPathConfig(await _async_card_url(hass), str(card_file), False),
        ]
    )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up the monitored device and register the card."""
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    add_extra_js_url(hass, await _async_card_url(hass))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload the monitored device and remove the card after the last entry."""
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    if not any(
        other.state is ConfigEntryState.LOADED
        for other in hass.config_entries.async_entries(DOMAIN)
        if other.entry_id != entry.entry_id
    ):
        remove_extra_js_url(hass, await _async_card_url(hass))
    return True
