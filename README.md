# Hitachi PRIMAIRY · ESP32 and Home Assistant

**Keep the wall controller and add Home Assistant.** This project was tested with a Hitachi **RPIM-3.0UNE1NH** and its **HCWA21NEWH** wired controller. The NodeMCU-32 proxy passes traffic in both directions. The original controller still supplies room temperature. Home Assistant can change the setpoint, mode and fan speed through the same link.

## Install the ESPHome controller first

1. **Choose the hardware.** [NodeMCU-32 inline proxy](docs/home-assistant.md#nodemcu-32-inline-proxy) keeps the wired controller. The [CYD alternative](docs/home-assistant.md#cyd-controller) uses a different transmitter pin and wiring. Both need signal conditioning.
2. **Install ESPHome firmware** and add the board through Home Assistant's ESPHome integration. [Installation and optional dashboard](docs/home-assistant.md#install-the-esphome-controller) · [NodeMCU wiring PDF](docs/images/proxy-nodemcu.pdf) · [Bench notes in Catalan](docs/proxy-banc.md)
3. **Choose a thermostat card.** Use **Hitachi Clima** directly or install **Hitachi PRIMAIRY Card** from the **Dashboard** category in Marketplace on Home Assistant 2026.11 or later. Marketplace updates the dashboard only.

<img src="docs/images/primairy-card.png" width="492" alt="The Hitachi PRIMAIRY card with power, set temperature, mode and fan controls">

## What worked on the bench

The wired controller resumed normal button operation after its reset. The proxy logged a local FAN command, local setpoints of 23 and 22 °C, and a Home Assistant request for 24 °C. Each request was followed by an ACK and the matching indoor unit status. [Restart and FAN](docs/samples/proxy-0.2.0-reset.csv) · [Changes from both controls](docs/samples/proxy-0.2.0-control.csv) · [Replay](docs/reproduce.md#inline-proxy)

**Limits.** Some room queries had no visible reply. The external ON/OFF input can override power commands. The breadboard needs continuous USB power and has no automatic bypass. [PCB R2](hardware/primairy-bridge-r2/README.md) remains an unqualified design with a different processor and pinout. [Remaining checks](docs/proxy-r2.md)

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

| HCWA21NEWH · J2 wiring | ESP32-2432S028 · touchscreen prototype |
| --- | --- |
| ![Wall controller PCB and labelled J2 connector](docs/images/j2.jpg) | ![Back of the dual USB board with P3 and CN1 along the lower edge](docs/images/cyd.jpg) |

**Keep the original controller installed for now.** The blue wire reaches about 1.33 V with the controller connected. The supply is labelled 12 V. Neither is a direct ESP32 GPIO connection. The [hardware guide](docs/hardware.md) explains the probe correction, level sensing and board variants.

## Project guide

- [Protocol reference](docs/protocol.md) covers framing, data fields, fan and mode codes, relay behaviour and startup.
- [Capture catalogue and reproduction](docs/reproduce.md) connects each claim to the raw recordings, photographs and tests.
- [Hardware and integration](docs/hardware.md) includes the proposed receiver, temperature sensor and development sequence.
- [Bench measurements](docs/bench-measurements.md) records the blue-wire levels, estimated load current, measured wall-controller consumption and remaining PCB tests. [TX bench wiring](docs/tx-bench.md).
- [Proxy and standalone PCB handoff](docs/pcb-proxy.md) maps the validated circuits and firmware to the R1 connectors, drivers, bypass and remaining tests.
- [R1 circuit review](docs/revisio-proxy-r1.md) compares the tested interface with the bidirectional proxy. The [interactive component map](docs/proxy-r1.html) groups the board by function and assembly status.
- [ESP32 Cheap Yellow Display community repository](https://github.com/witnessmenow/ESP32-Cheap-Yellow-Display/tree/main) documents board variants, connector pinouts and example projects.
- [Catalan lab notebook](protocol/README.md) preserves the per-capture observations and manual references. [CYD wiring notes in Catalan (PDF)](docs/Hitachi-CYD.pdf).
- [ESPHome listener](protocol/esphome/primairy-rx.yaml) targets the LoLin D32. The [C++ command model](protocol/model_tx.h) runs offline.

Results apply to this installation. The equipment manuals, private photos outside the selected set and local credentials are excluded.

## License

The original software and configuration examples in this repository are available under the [MIT License](LICENSE).
