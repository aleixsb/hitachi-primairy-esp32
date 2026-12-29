# Hitachi PRIMAIRY · ESP32 and Home Assistant

## Home Assistant Marketplace

**First, install the Hitachi control firmware on a compatible ESP32 using ESPHome.** [ESPHome firmware installation guide](docs/home-assistant.md#install-the-esphome-controller)

Add the ESP32 to Home Assistant through the built-in ESPHome integration. Once **Hitachi Clima** appears on the ESPHome device, install **Hitachi PRIMAIRY Card** from the **Dashboard** category in Marketplace. The card requires Home Assistant 2026.11 or later. Add the card to your dashboard and select **Hitachi Clima**. [Dashboard card setup](docs/home-assistant.md#add-the-optional-dashboard-card)

<img src="docs/images/primairy-card.png" width="492" alt="The Hitachi PRIMAIRY card with power, set temperature, mode and fan controls">

## Project overview

A field study of the **RPIM-3.0UNE1NH** indoor unit and **HCWA21NEWH** wired wall controller. The goal is to read the unit in Home Assistant and eventually replace the wall controller with an ESP32 touchscreen that works locally.

**Current status.** The original controller sent the commands in these recordings. The ESPHome receiver example reads the bus, and a control-capable CYD running newer firmware can also send MODE, FAN and SET commands. Home Assistant supports both setups.

![Actual blue-wire waveform with the eight decoded bytes and room temperature highlighted](docs/images/ambient.png)

The green region contains `DC 02`, a little-endian reading of 732. Subtract 500 and divide by 10 to recover **23.2 °C room temperature**. The target temperature appears in a different field. [Original voltage samples](protocol/captures/nivells/tx-connectat-x10.csv) · [Decode this trace](docs/reproduce.md)

## What the two wires tell us

| Question | Finding | Evidence |
| --- | --- | --- |
| Where should Home Assistant get its state? | The indoor unit repeatedly sends a 35-byte status on **yellow**. It reports mode, fan selection, SET and room temperature. | [Before and after a FAN press](docs/samples/fan.csv) |
| What does the wall controller do? | On **blue** it answers room-temperature requests, sends 29-byte commands and takes part in startup. | [First five seconds of startup](docs/samples/startup.csv) |
| Why does ON/OFF revert after a few seconds? | With the external relay in control, the unit acknowledges a button press and continues to report the relay's selection. | [Two opposing requests](docs/samples/override.csv) |
| Is the connector H-Link? | At J2 we measured two inverted serial signals. The controller prints `Hisense WiredControl has started!` at boot. The observed command length differs from the related Hisense implementation. | [Protocol and comparison](docs/protocol.md) |

## Try a recording

From the repository root, use Python 3.9 or later. This reads a local file and needs no hardware or third-party packages.

```sh
python3 -B protocol/kingst.py protocol/captures/kingst/hitachi-fan-set-01.kvdat
```

Expect **496 valid frames**, including four fan commands, four SET commands and eight acknowledgements. [Replay the six recordings, run the C++ tests and recover a frame from a photograph](docs/reproduce.md).

## Hardware

| HCWA21NEWH · J2 wiring | ESP32-2432S028 · proposed touchscreen |
| --- | --- |
| ![Wall controller PCB and labelled J2 connector](docs/images/j2.jpg) | ![Back of the dual USB board with P3 and CN1 along the lower edge](docs/images/cyd.jpg) |

**Keep the original controller installed for now.** The blue wire reaches about 1.33 V with the controller connected. The supply is labelled 12 V. Neither is a direct ESP32 GPIO connection. The [hardware guide](docs/hardware.md) explains the probe correction, level sensing, board variants and outstanding transmitter tests.

## Project guide

- [Protocol reference](docs/protocol.md) covers framing, data fields, fan and mode codes, relay behaviour and startup.
- [Capture catalogue and reproduction](docs/reproduce.md) connects each claim to the raw recordings, photographs and tests.
- [Hardware and integration](docs/hardware.md) includes the proposed receiver, temperature sensor and development sequence.
- [ESP32 Cheap Yellow Display community repository](https://github.com/witnessmenow/ESP32-Cheap-Yellow-Display/tree/main) documents board variants, connector pinouts and example projects.
- [Catalan lab notebook](protocol/README.md) preserves the per-capture observations and manual references. [CYD wiring notes in Catalan (PDF)](docs/Hitachi-CYD.pdf).
- [ESPHome listener](protocol/esphome/primairy-rx.yaml) targets the LoLin D32. The [C++ command model](protocol/model_tx.h) runs offline.

Results apply to this installation. The equipment manuals, private photos outside the selected set and local credentials are excluded.

## License

The original software and configuration examples in this repository are available under the [MIT License](LICENSE).
