# Hitachi PRIMAIRY in Home Assistant

Use Home Assistant **2026.11 or later** with a receiver already added through the built-in ESPHome integration. The integration detects the [CYD receiver package](../protocol/esphome/primairy-cyd-rx.yaml) and the [LoLin D32 receiver](../protocol/esphome/primairy-rx.yaml) from their enabled mode sensor.

<img src="images/primairy-card.png" width="492" alt="The Hitachi PRIMAIRY dashboard card with example readings in Catalan">

For a CYD configured in ESPHome Device Builder, put `primairy-cyd-rx.yaml` and [`primairy.h`](../protocol/esphome/primairy.h) next to the device configuration. Merge the following entry into its `packages` section. The [hardware guide](hardware.md) covers the receiver interface.

```yaml
packages:
  primairy: !include primairy-cyd-rx.yaml
```

## Install

Once this version is available on GitHub, open **Settings → Marketplace → Add from link**, paste `https://github.com/aleixsb/hitachi-primairy-esp32`, and choose **Integration** if prompted. Install **Hitachi PRIMAIRY** and open its setup page. For a local checkout, copy [custom_components/hitachi_primairy](../custom_components/hitachi_primairy) into Home Assistant’s `/config/custom_components/` and restart Home Assistant.

1. In **Settings → Devices & services → Add integration**, select **Hitachi PRIMAIRY** and choose the ESPHome receiver.
2. Reload the browser or reopen the Home Assistant app so it loads the bundled card.
3. Edit a dashboard, add a **Hitachi PRIMAIRY** card and choose the status sensor created by the integration. Repeat for each receiver you want to monitor.

The same card can also be added in the dashboard YAML. Copy the actual entity ID from the status sensor’s settings.

```yaml
type: custom:hitachi-primairy-card
entity: sensor.hitachi_primairy_status
title: Menjador
```

## Interpret the readings

The Hitachi device exposes five read-only entities for dashboards and automations. Use **Room temperature**, **Set temperature**, **Selected mode**, and **Fan selection** as individual sensors. The **Status** sensor reports observed power and keeps the attributes used by the bundled dashboard card.

| Reading | Meaning |
| --- | --- |
| Room temperature | Temperature reported by the indoor unit. The card displays the source’s Home Assistant temperature unit. |
| Set temperature | Target reported by the unit. The card displays an inactive setpoint in fan-only mode. |
| Mode | The indoor unit’s selected heating, cooling, dry, fan-only or automatic mode. |
| Fan selection | The selected speed. Actual motor speed is outside the data available from the receiver. |
| Observed power | The CYD firmware identifies on and off for the observed heating codes. Other modes and the LoLin D32 receiver show **Power unverified** while readings are available. |
| No data | The receiver has yet to report status, has timed out, or is disconnected from Home Assistant. |

In receiver-only setups, the wired controller continues to operate the indoor unit. The original ESPHome entities remain available for your existing automations and history. The integration follows entity ID changes through the Home Assistant registry. When the receiver stops sending readings, the four individual sensors become unavailable and **Status** reports **No data**.

If the receiver does not appear during setup, open its device page in ESPHome and check that its **Primairy mode** or **Mode seleccionat** entity exists and is enabled. Keep the receiver package’s original ESPHome entity names. Home Assistant display names and entity IDs can be customized.

## Control from the dashboard

The card detects the **Hitachi Clima** entity on the selected ESPHome receiver. Use the buttons beside the setpoint and the mode and fan selectors. When the firmware reports a result, the card shows whether the indoor unit confirmed the change. The same climate entity is available for Home Assistant automations. With a receiver that only listens to the bus, the card displays the readings.

The available controls follow the current operating mode. The power button switches the unit off in heating or starts it in heating when it is off. Dry uses automatic fan, and fan-only uses a manual fan speed with no adjustable setpoint.

## Publishing

The [release notes](releases/0.2.2.md) describe version `0.2.2`. The package uses the existing GitHub repository and includes the JavaScript card inside the integration. A published GitHub release with a matching tag makes that version available by repository link. The [Home Assistant Contributors Marketplace guide](https://contributors.home-assistant.io/marketplace/) covers releases and catalog submission.
