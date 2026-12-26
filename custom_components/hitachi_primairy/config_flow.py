"""Select the ESPHome receiver to monitor."""

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_DEVICE_ID
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
)

from .const import DOMAIN
from .source import async_source_entities


class HitachiPrimairyConfigFlow(ConfigFlow, domain=DOMAIN):
    """Configure one monitor per ESPHome device."""

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Find ESPHome devices publishing the unit's status."""
        registry = dr.async_get(self.hass)
        candidates = {
            device.id: device.name_by_user or device.name or device.id
            for entry in self.hass.config_entries.async_entries("esphome")
            for device in dr.async_entries_for_config_entry(registry, entry.entry_id)
            if "mode" in async_source_entities(self.hass, device.id)
        }
        configured = {
            entry.data[CONF_DEVICE_ID] for entry in self._async_current_entries()
        }
        available = {
            key: label for key, label in candidates.items() if key not in configured
        }

        errors = {}
        if user_input is not None:
            device_id = user_input[CONF_DEVICE_ID]
            if device_id in configured:
                return self.async_abort(reason="already_configured")
            if device_id in available:
                await self.async_set_unique_id(device_id)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=available[device_id],
                    data={CONF_DEVICE_ID: device_id},
                )
            errors[CONF_DEVICE_ID] = "invalid_device"

        if not available:
            reason = "already_configured" if candidates else "no_receivers"
            return self.async_abort(reason=reason)

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_DEVICE_ID): SelectSelector(
                        SelectSelectorConfig(
                            options=[
                                SelectOptionDict(value=key, label=label)
                                for key, label in sorted(
                                    available.items(), key=lambda item: item[1].casefold()
                                )
                            ]
                        )
                    )
                }
            ),
            errors=errors,
        )
