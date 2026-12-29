# Hitachi PRIMAIRY in Home Assistant

An ESP32 running ESPHome reads the Hitachi bus and sends supported commands. Home Assistant's built-in [ESPHome integration](https://www.home-assistant.io/integrations/esphome/) imports the device and its entities. The dashboard card uses those entities directly.

## Install the ESPHome controller

The [CYD controller example](../protocol/esphome/primairy-cyd-controller.example.yaml) is for the ESP32-2432S028 with the Hitachi receive and transmit interfaces. Start with the [hardware guide](hardware.md). Use the control package with a validated transmitter interface and the ESP32 as the sole transmitter on the command wire.

1. Copy the example YAML, [the receive package](../protocol/esphome/primairy-cyd-rx.yaml), [the control package](../protocol/esphome/primairy-cyd-control.yaml) and [the frame reader](../protocol/esphome/primairy.h) from the same Git tag into the ESPHome configuration directory.
2. Set the device name in the example and add `wifi_ssid`, `wifi_password` and `primairy_api_key` to your ESPHome `secrets.yaml`. The key is used for the native API and encrypted OTA updates. [ESPHome API](https://esphome.io/components/api/#configuration-variables) · [ESPHome OTA](https://esphome.io/components/ota/esphome/#encryption)
3. Validate, compile and install the example with ESPHome. In Home Assistant, add the device using **Settings → Devices & services → ESPHome**.
4. Open **Hitachi Clima** on the ESPHome device page. You can use this entity with the [built-in Thermostat card](https://www.home-assistant.io/dashboards/thermostat/) and with automations.

The thermostat is the source for setpoint, mode and fan speed. The room-temperature sensor is also available for temperature history, and the command result is available as a diagnostic sensor.

For a receive-only installation, include just the receive package and `primairy.h` in your device configuration. The [LoLin D32 receiver](../protocol/esphome/primairy-rx.yaml) is also supported for passive reading. Use an Entities card to display the sensors on a receiver-only device.

## Add the optional dashboard card

Use Home Assistant 2026.11 or later. In **Settings → Marketplace**, install **Hitachi PRIMAIRY Card** from the **Dashboard** category. To install from a checkout, copy [the JavaScript module](../dist/hitachi-primairy-card.js) to Home Assistant's `/config/www/`, add `/local/hitachi-primairy-card.js` as a JavaScript module in **Settings → Dashboards → Resources**, and reload the dashboard.

Add a **Hitachi PRIMAIRY** card to your dashboard and choose the ESPHome **Hitachi Clima** entity. To show the firmware's command messages, also select **Primairy resultat de l'ordre** from that ESPHome device as the optional command result sensor. A card configured with just the thermostat uses the state reported by the indoor unit to verify the change.

Use the actual entity IDs if editing the dashboard YAML.

```yaml
type: custom:hitachi-primairy-card
entity: climate.hitachi_clima
command_result_entity: sensor.primairy_resultat_de_l_ordre
title: Living room
```

| Reading or control | Meaning |
| --- | --- |
| Room temperature | Temperature reported by the indoor unit via the ESPHome thermostat. |
| Set temperature | Target reported by the unit. The controls are inactive in off and fan-only modes. |
| Mode | The indoor unit's selected mode. |
| Fan | Selected fan speed. Dry uses automatic fan. Fan-only uses a manual speed. |
| Power | The power button switches the unit off in heating or starts it in heating when the unit is off. In other modes the power observation is unverified. |
| Command result | The status of the latest command. The displayed mode, fan and setpoint are observed values from the indoor unit. |
| No data | The device is disconnected or the indoor unit has stopped providing usable readings. |

## Physical panel and wall temperature

The controller example also works on a CYD with its display unused. To add controls to an existing LVGL panel, include the [panel control widgets](../protocol/esphome/primairy-cyd-control-ui.yaml) after the control package and the panel configuration that defines the `primairy_page` page. The screen and Home Assistant use the same command scripts.

The optional [DS18B20](../protocol/esphome/primairy-cyd-room.yaml) and [BME680](../protocol/esphome/primairy-cyd-room-bme680.yaml) packages provide a local wall-temperature sample to the controller. Include at most one. These packages require the control package. The controller can answer room-temperature queries while a valid wall sample is fresh.

The Hitachi may apply an external ON/OFF input. This firmware supports the tested Hitachi PRIMAIRY protocol and does not emulate the original controller's startup handshake.

## Releases

The [0.3.0 release notes](releases/0.3.0.md) describe the firmware and standalone dashboard module. ESPHome builds and installs the firmware. Home Assistant Marketplace distributes the dashboard module. Both come from the same GitHub repository.
