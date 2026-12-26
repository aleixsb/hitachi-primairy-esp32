"""Expose the combined receiver snapshot as a read-only sensor."""

from collections.abc import Callable

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_DEVICE_ID
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import async_track_state_change_event

from .const import DOMAIN
from .source import async_source_entities, read_snapshot


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add a status sensor for the selected receiver."""
    async_add_entities([PrimairyStatus(entry.data[CONF_DEVICE_ID], entry.title)])


class PrimairyStatus(SensorEntity):
    """Report the current status of the indoor unit."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_has_entity_name = True
    _attr_options = ["on", "off", "unverified", "no_data"]
    _attr_should_poll = False
    _attr_translation_key = "status"

    def __init__(self, device_id: str, receiver_name: str) -> None:
        """Initialize from a receiver in the device registry."""
        self._source_device = device_id
        self._sources: dict[str, str] = {}
        self._unsubscribe: Callable[[], None] | None = None
        self._attr_native_value, self._attr_extra_state_attributes = read_snapshot({})
        self._attr_unique_id = f"{device_id}_status"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            name=f"Hitachi PRIMAIRY ({receiver_name})",
            manufacturer="Hitachi",
            model="PRIMAIRY",
        )

    async def async_added_to_hass(self) -> None:
        """Listen for state changes and registry edits on the receiver."""
        await super().async_added_to_hass()
        self.async_on_remove(
            self.hass.bus.async_listen(
                er.EVENT_ENTITY_REGISTRY_UPDATED, self._registry_updated
            )
        )
        self.async_on_remove(self._remove_state_listener)
        self._bind_sources()
        self._refresh()

    @callback
    def _remove_state_listener(self) -> None:
        if self._unsubscribe is not None:
            self._unsubscribe()
            self._unsubscribe = None

    @callback
    def _bind_sources(self) -> bool:
        sources = async_source_entities(self.hass, self._source_device)
        if sources == self._sources:
            return False
        self._remove_state_listener()
        self._sources = sources
        if sources:
            self._unsubscribe = async_track_state_change_event(
                self.hass, list(sources.values()), self._state_updated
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
        states = {
            role: self.hass.states.get(entity_id)
            for role, entity_id in self._sources.items()
        }
        value, attributes = read_snapshot(states)
        if (
            value == self._attr_native_value
            and attributes == self._attr_extra_state_attributes
        ):
            return
        self._attr_native_value = value
        self._attr_extra_state_attributes = attributes
        self.async_write_ha_state()
