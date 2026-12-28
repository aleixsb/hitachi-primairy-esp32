"""Share ESPHome state updates across the Hitachi sensors."""

import logging
from collections.abc import Callable

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_DEVICE_ID
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .const import DOMAIN
from .source import PrimairySnapshot, async_source_entities, read_snapshot

_LOGGER = logging.getLogger(__name__)
_CONTROL_ROLES = {"climate", "command_result"}


class PrimairyCoordinator(DataUpdateCoordinator[PrimairySnapshot]):
    """Monitor one receiver for the lifetime of the config entry."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Subscribe to the configured receiver's entities."""
        super().__init__(
            hass, _LOGGER, config_entry=entry, name=entry.title, always_update=False
        )
        self.device_id = entry.data[CONF_DEVICE_ID]
        self.device_info = DeviceInfo(
            identifiers={(DOMAIN, self.device_id)},
            name=f"Hitachi PRIMAIRY ({entry.title})",
            manufacturer="Hitachi",
            model="PRIMAIRY",
        )
        self._sources: dict[str, str] = {}
        self._unsubscribe: Callable[[], None] | None = None
        self.data = read_snapshot({})
        entry.async_on_unload(self._remove_state_listener)
        entry.async_on_unload(
            hass.bus.async_listen(
                er.EVENT_ENTITY_REGISTRY_UPDATED, self._registry_updated
            )
        )
        self._bind_sources()
        self._refresh()

    @callback
    def _remove_state_listener(self) -> None:
        if self._unsubscribe is not None:
            self._unsubscribe()
            self._unsubscribe = None

    @callback
    def _bind_sources(self) -> bool:
        sources = async_source_entities(self.hass, self.device_id)
        if sources == self._sources:
            return False
        self._remove_state_listener()
        self._sources = sources
        # The card reads the native climate and command result states directly.
        readings = [
            entity_id
            for role, entity_id in sources.items()
            if role not in _CONTROL_ROLES
        ]
        if readings:
            self._unsubscribe = async_track_state_change_event(
                self.hass, readings, self._state_updated
            )
        return True

    @callback
    def _registry_updated(self, _event: Event) -> None:
        if self._bind_sources():
            self._refresh()

    @callback
    def _state_updated(self, _event: Event) -> None:
        self._refresh()

    @callback
    def _refresh(self) -> None:
        snapshot = self._read_sources()
        if snapshot != self.data:
            self.async_set_updated_data(snapshot)

    async def _async_update_data(self) -> PrimairySnapshot:
        """Read the current states when Home Assistant requests an update."""
        return self._read_sources()

    @callback
    def _read_sources(self) -> PrimairySnapshot:
        return read_snapshot(
            {
                role: self.hass.states.get(entity_id)
                for role, entity_id in self._sources.items()
                if role not in _CONTROL_ROLES
            },
            climate_entity_id=self._sources.get("climate"),
            command_result_entity_id=self._sources.get("command_result"),
        )
