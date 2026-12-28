"""Find the receivers' sensors and interpret their published readings."""

import math
import unicodedata
from collections.abc import Mapping
from dataclasses import dataclass

from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT
from homeassistant.core import HomeAssistant, State, callback
from homeassistant.helpers import entity_registry as er

_SOURCE_NAMES = {
    "room": (
        "sensor",
        "Primairy room temperature",
        "Temperatura ambient informada per la unitat",
    ),
    "target": ("sensor", "Primairy set temperature", "Consigna informada per la unitat"),
    "mode": ("sensor", "Primairy mode", "Mode seleccionat"),
    "fan": ("sensor", "Primairy fan selection", "Velocitat seleccionada del ventilador"),
    "power": ("sensor", "Primairy power observation"),
    "climate": ("climate", "Hitachi Clima"),
    "command_result": ("sensor", "Primairy resultat de l'ordre"),
}

_NO_READING = {"", "unknown", "unavailable", "no data", "sense dades", "nan"}
_MODES = {
    "calefaccio": "heat",
    "fred": "cool",
    "deshumidificacio": "dry",
    "ventilacio": "fan_only",
    "automatic": "auto",
}
_FANS = {"automatica": "auto", "baixa": "low", "mitjana": "medium", "alta": "high"}
_POWERS = {"on": "on", "off": "off", "unverified": "unverified"}


@dataclass(frozen=True, slots=True)
class PrimairySnapshot:
    """The latest readings from one ESPHome receiver."""

    power: str
    room_temperature: float | None
    room_unit: str | None
    target_temperature: float | None
    target_unit: str | None
    mode: str | None
    fan: str | None
    climate_entity_id: str | None
    command_result_entity_id: str | None

    def status_attributes(self) -> dict[str, bool | float | str | None]:
        """Return the attributes used by existing dashboards and automations."""
        attributes: dict[str, bool | float | str | None] = {
            "primairy_monitor": True,
            "room_temperature": self.room_temperature,
            "room_unit": self.room_unit,
            "target_temperature": self.target_temperature,
            "target_unit": self.target_unit,
            "mode": self.mode,
            "fan": self.fan,
        }
        if self.climate_entity_id:
            attributes["climate_entity_id"] = self.climate_entity_id
            if self.command_result_entity_id:
                attributes["command_result_entity_id"] = self.command_result_entity_id
        return attributes


def _normalize(value: str) -> str:
    """Ignore accents, case and trailing spaces in firmware strings."""
    plain = unicodedata.normalize("NFKD", value).encode("ascii", "ignore")
    return plain.decode("ascii").lower().strip()


@callback
def async_source_entities(hass: HomeAssistant, device_id: str) -> dict[str, str]:
    """Look up enabled readings and controls by their original ESPHome names."""
    entries = [
        (entry, _normalize(entry.original_name or entry.name or ""))
        for entry in er.async_entries_for_device(er.async_get(hass), device_id)
        if entry.platform == "esphome" and not entry.disabled
    ]
    sources = {}
    for role, (domain, *aliases) in _SOURCE_NAMES.items():
        for alias in aliases:
            name = _normalize(alias)
            matches = [
                entry.entity_id
                for entry, original in entries
                if entry.domain == domain
                and (original == name or original.endswith(f" {name}"))
            ]
            if len(matches) == 1:
                sources[role] = matches[0]
                break
    return sources


def _temperature(state: State | None) -> tuple[float | None, str | None]:
    if state is None:
        return None, None
    try:
        value = float(state.state)
    except ValueError:
        return None, None
    if not math.isfinite(value):
        return None, None
    return value, state.attributes.get(ATTR_UNIT_OF_MEASUREMENT)


def _selection(state: State | None, values: Mapping[str, str]) -> str | None:
    value = _normalize(state.state) if state else ""
    return None if value in _NO_READING else values.get(value, "unknown")


def read_snapshot(
    states: Mapping[str, State | None],
    *,
    climate_entity_id: str | None = None,
    command_result_entity_id: str | None = None,
) -> PrimairySnapshot:
    """Read the latest values, preserving missing and unverified states."""
    room, room_unit = _temperature(states.get("room"))
    target, target_unit = _temperature(states.get("target"))
    mode = _selection(states.get("mode"), _MODES)
    fan = _selection(states.get("fan"), _FANS)
    power = _selection(states.get("power"), _POWERS)

    has_reading = any(value is not None for value in (room, target, mode, fan))
    if power is None or power == "unknown":
        power = "unverified" if has_reading else "no_data"

    return PrimairySnapshot(
        power=power,
        room_temperature=room,
        room_unit=room_unit,
        target_temperature=target,
        target_unit=target_unit,
        mode=mode,
        fan=fan,
        climate_entity_id=climate_entity_id,
        command_result_entity_id=command_result_entity_id,
    )
