"""Expose the Hitachi indoor unit's read-only sensors."""

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import PrimairyCoordinator
from .source import PrimairySnapshot


@dataclass(frozen=True, kw_only=True)
class PrimairySensorDescription(SensorEntityDescription):
    """Describe a reading from the shared receiver snapshot."""

    read_value: Callable[[PrimairySnapshot], float | str | None]
    read_unit: Callable[[PrimairySnapshot], str | None] | None = None


SENSORS = (
    PrimairySensorDescription(
        key="status",
        translation_key="status",
        device_class=SensorDeviceClass.ENUM,
        options=["on", "off", "unverified", "no_data"],
        read_value=lambda data: data.power,
    ),
    PrimairySensorDescription(
        key="room_temperature",
        translation_key="room_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        read_value=lambda data: data.room_temperature,
        read_unit=lambda data: data.room_unit,
    ),
    PrimairySensorDescription(
        key="target_temperature",
        translation_key="target_temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        suggested_display_precision=1,
        read_value=lambda data: data.target_temperature,
        read_unit=lambda data: data.target_unit,
    ),
    PrimairySensorDescription(
        key="mode",
        translation_key="mode",
        device_class=SensorDeviceClass.ENUM,
        icon="mdi:hvac",
        options=["heat", "cool", "dry", "fan_only", "auto", "unrecognized"],
        read_value=lambda data: data.mode,
    ),
    PrimairySensorDescription(
        key="fan_selection",
        translation_key="fan_selection",
        device_class=SensorDeviceClass.ENUM,
        icon="mdi:fan",
        options=["auto", "low", "medium", "high", "unrecognized"],
        read_value=lambda data: data.fan,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the status and individual readings to the same Hitachi device."""
    coordinator = PrimairyCoordinator(hass, entry)
    async_add_entities(
        PrimairySensor(coordinator, description) for description in SENSORS
    )


class PrimairySensor(CoordinatorEntity[PrimairyCoordinator], SensorEntity):
    """Report a reading for the indoor unit."""

    _attr_has_entity_name = True
    entity_description: PrimairySensorDescription

    def __init__(
        self, coordinator: PrimairyCoordinator, description: PrimairySensorDescription
    ) -> None:
        """Initialize an entity with a stable receiver-specific identifier."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_device_info = coordinator.device_info
        self._attr_unique_id = f"{coordinator.device_id}_{description.key}"

    @property
    def available(self) -> bool:
        """Keep the status available to report a loss of receiver data."""
        return super().available and (
            self.entity_description.key == "status"
            or self.coordinator.data.power != "no_data"
        )

    @property
    def native_value(self) -> float | str | None:
        """Return the value reported by the receiver."""
        value = self.entity_description.read_value(self.coordinator.data)
        return "unrecognized" if value == "unknown" else value

    @property
    def native_unit_of_measurement(self) -> str | None:
        """Interpret temperature readings in the source entity's unit."""
        if read_unit := self.entity_description.read_unit:
            return read_unit(self.coordinator.data) or UnitOfTemperature.CELSIUS
        return None

    @property
    def extra_state_attributes(self) -> dict[str, bool | float | str | None] | None:
        """Preserve the status attributes used by existing cards."""
        if self.entity_description.key == "status":
            return self.coordinator.data.status_attributes()
        return None
