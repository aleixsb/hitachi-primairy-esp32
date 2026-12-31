# From the wall connector to an ESP32

[Project](../README.md) · [Protocol](protocol.md) · [Two-page circuit drawing in Catalan](Hitachi-CYD.pdf) · [Bench measurements](bench-measurements.md) · [PCB proxy handoff](pcb-proxy.md)

**Board selection.** Use the [NodeMCU inline guide](home-assistant.md#nodemcu-32-inline-proxy) and [wiring PDF](images/proxy-nodemcu.pdf) for the validated breadboard. GPIO22 drives yellow on this proxy. The CYD example below uses GPIO22 for blue. The maps are incompatible.

**Keep the HCWA21NEWH connected during passive development.** It supplies room readings, participates in the startup exchange and provides a working fallback. A touchscreen replacement becomes practical once the new controller can handle those duties locally, including after a power cut or loss of Wi-Fi.

## What was measured

![J2 on the original wired controller](images/j2.jpg)

| J2 marking | Wire here | Direction | Kingst |
| --- | --- | --- | --- |
| WRED-RXD | Yellow | Unit → wall, status and queries | CH0 |
| WRED-TXD | Blue | Wall → unit, commands and replies | CH1 |
| GND | Black | Local reference | GND |
| +12V | Red | Wall supply | Unprobed |

These colours apply to the photographed cable. Verify markings at each end. The PRIMAIRY R410A technical catalogue, drawing 1820992.G on printed page 124, identifies CN6 as WIRED CON and CN16 as the external input. CN19 appears as an optional Wi-Fi connector. Its presence and operation on this board are unverified.

> [!WARNING]
> Disconnect power and verify absence of voltage before changing connections. A 12 V label alone cannot establish electrical isolation. The [OpenOSC documentation](https://github.com/bve/OpenOSC) describes the shared probe and USB ground. Check the entire ground path, including any PC, logic analyser and USB supply. If isolation is uncertain, stop and use suitably isolated equipment with qualified help. Keep 12 V off the ESP32 and all data pins.

### Why the original scope reading was 0.13 V

The physical probe was set to ×10 while the OpenOSC display was at ×1. An isolated [AAA battery check](../protocol/captures/nivells/pila-aaa-50mv-x1.csv) showed a 0.138 V step. The battery was labelled 1.5 V and its actual voltage was unknown. The decisive measurement was repeating TX with **both settings at ×10**.

| Recording | What the file contains | Interpretation |
| --- | --- | --- |
| [Blue, connected](../protocol/captures/nivells/tx-connectat-x10.csv) | DC, 500 mV/div, ×10 matched | Low −0.015 V, high 1.326 V, swing 1.341 V. Already corrected |
| [Blue, early](../protocol/captures/nivells/tx-50mv-x1.csv) | 0.134 V swing, display ×1 | About 1.34 V after correction |
| [Yellow, connected](../protocol/captures/nivells/groc-connectat-b1-x10.csv) | DC, 1 V/div, ×10 matched | Low −0.066 V, high 2.109 V, swing 2.175 V |
| [Yellow, RX 17](../protocol/captures/rx_17.csv) | 0.221 V swing, display ×1 | About 2.21 V if the probe was still at ×10. Use the matched capture above as the voltage reference |
| [Blue, wall side alone](../protocol/captures/nivells/tx-separat-x10-5vdiv.csv) | DC, 5 V/div, ×10 matched | About 1.63 V swing. Repeat at 500 mV/div before comparing loads |

The scale error affects voltage, leaving timing intact. The disconnected test still decoded a 23.2 °C report. It establishes that the controller can produce a waveform on its own. It leaves the driver's electrical topology, required current and the indoor input thresholds unknown.

The [ESP32 datasheet](https://documentation.espressif.com/esp32_datasheet_en.pdf) specifies a minimum guaranteed input high of 0.75 × VDD, or 2.475 V at 3.3 V. Both observed swings are below that value. A generic 3.3/5 V I²C level converter assumes different levels and adds pull-ups to the signal. Leave it out. A successful logic-analyser decode at 0.60 V establishes a useful sensing threshold only.

## Which ESP32?

![ESP32-2432S028 with USB-C and Micro-USB on the left](images/cyd.jpg)

The **LoLin D32** is an ESP32 development board. The [ESPHome listener](../protocol/esphome/primairy-rx.yaml) is for that board. The pictured **ESP32-2432S028** is an ESP32 touchscreen board, often called a Cheap Yellow Display (CYD). Its dual-USB layout makes it a candidate for a standalone wall UI.

The [ESP32 Cheap Yellow Display community repository](https://github.com/witnessmenow/ESP32-Cheap-Yellow-Display/tree/main) collects board documentation and example projects. Use the [board variant guide](https://github.com/witnessmenow/ESP32-Cheap-Yellow-Display/blob/main/cyd.md) to compare the single- and dual-USB layouts, and the [pinout reference](https://github.com/witnessmenow/ESP32-Cheap-Yellow-Display/blob/main/PINS.md) to check CN1 and P3 against the markings on your board.

| Proposed CYD use | Where to look, USB sockets on the left |
| --- | --- |
| Receive yellow through a comparator | GPIO35 on P3, bottom right. Input only |
| Blue transmit path | GPIO22 on P3 through the qualified bench buffer and 100 Ω. Keep it separate from the original blue transmitter |
| Temperature sensor | GPIO27 on CN1, between microSD and P3 |
| Receiver supply | 3V3 and GND on CN1, verify with markings and measurement |
| Display backlight | GPIO21, leave assigned to the display |
| Debug console | Side TX/RX connector, keep free |

GPIO32 and GPIO33 from the D32 example conflict with touchscreen functions on this CYD. Do not flash the D32 YAML unchanged. The proposed CYD receiver listens to yellow only. Blue diagnostics require another independent receiver and a verified free input.

## Proposed receiver and room sensor

The [drawing on page 2](Hitachi-CYD.pdf) shows the LM393 circuit validated on the yellow wire. It uses a common ground and provides level conversion without galvanic isolation. The D32 configuration separately assumes an isolated front end. Supply the CYD through a single suitable 5 V USB source. Available current on the Hitachi rail is unknown.

| Quantity | Part | Purpose |
| ---: | --- | --- |
| 1 | [LM393P](https://www.ti.com/lit/ds/symlink/lm393.pdf), DIP-8 | Non-inverting comparator with open-collector output |
| 1 each | 47 kΩ, 33 kΩ, 100 kΩ, 10 kΩ, preferably 1% | Input and reference dividers |
| 2 | 4.7 kΩ | Comparator and sensor pull-ups, omit the sensor one if fitted on its module |
| 1 each | 100 nF ceramic, BAT85 Schottky | Supply bypass and negative input clamp |
| 1 | [DS18B20](https://www.analog.com/media/en/technical-documentation/data-sheets/ds18b20.pdf), three-wire connection | Independent local room temperature |
| As needed | Mating connectors, insulated leads, prototype board | Reversible harness and bench assembly |

Build on the bench first. The pin numbers below refer to the DIP-8 package viewed from above.

1. Connect pin 8 to 3V3 and pin 4 to GND. Place 100 nF directly between them. The common-ground version requires a verified safe reference shared with J2 black.
2. Run 100 kΩ from 3V3 to REF and 10 kΩ from REF to GND. Connect REF to pins 2 and 6. Tie pin 5 to GND and leave pin 7 open.
3. Put 47 kΩ between the yellow input and pin 3, with 33 kΩ from pin 3 to GND. The BAT85 band goes to pin 3 and the anode to GND. This clamp has limited protection and cannot make the receiver safe for an unknown voltage.
4. Pull pin 1 up to 3V3 through 4.7 kΩ. Check this output with the scope before routing it to P3 GPIO35. The comparator preserves polarity, so the receiving UART still needs inversion.
5. Connect sensor VDD to 3V3, GND to GND and DQ to CN1 GPIO27 with a 4.7 kΩ pull-up to 3V3. Place it away from display heat. Compare readings with the backlight on and off.

Nominal REF is 3.3 × 10 / 110 = 0.30 V. The input divider scales by 33 / 80, giving a line threshold near **0.73 V**. Validate the threshold, input range, noise, edge quality and loading in hardware. Check that the normal status stream remains intact under display and Wi-Fi load.

## Home Assistant development path

1. **Replay first.** Run the [offline tests](reproduce.md). The C++ listener supports normal status, room queries and replies, and MODE/FAN/SET. It ignores startup, ACK and power commands. The observed OFF state `04` currently appears as unknown in the listener.
2. **Listen passively.** On a D32 with isolated, polarity-preserving 3.3 V outputs, GPIO33 receives the yellow copy and GPIO32 the blue copy. Put local `wifi_ssid`, `wifi_password` and `primairy_api_key` values in `protocol/esphome/secrets.yaml`. Validate with `esphome config protocol/esphome/primairy-rx.yaml`. Keep the secrets file private. The [UART configuration](https://esphome.io/components/uart/) needs to match the final interface polarity. Configuration and code generation were checked. Full firmware build, deployment and Home Assistant operation are pending.
3. **Compare against the wall.** Check SET and room independently, each fan level, OFF and loss of valid status. Prefer fresh yellow status for Home Assistant. The blue diagnostics describe requests. The current example expires unit readings after five seconds.
4. **Bench-test the blue transmitter.** The [measurements](bench-measurements.md#fil-blau) give a connected high of 1.326 V and a load-current estimate of 0.20 mA during a high bit. The [TLC272CP bench prototype](tx-bench.md) was validated first with its dummy load and then as the sole transmitter on the indoor unit's blue wire.
5. **Qualify the proxy.** First characterize the yellow receiver at the original wall controller and validate the yellow transmitter toward it. Retain the wall controller in the circuit through the bypass contacts and forward the original room-temperature exchanges. See the [R1 test order](pcb-proxy.md#ordre-de-proves-per-tancar-la-pcb).
6. **Qualify standalone separately.** Establish which startup responses are required, test local room reporting and confirm stable recovery after loss of power, sensor and network. Retain the original plug-in controller for rollback.

### Installation settings worth preserving

The local Hitachi PRIMAIRY R410A technical catalogue (July 2020, printed pages 144–146) describes the room-sensor weighting for cooling and heating, settings 4 and 12. The endpoints are wall sensor at 0 and indoor sensor at 10. The installed values remain unverified. A replacement should preserve room reporting until the actual configuration and fallback have been tested.

Section 12.6 on page 151 explains external ON/OFF priority. Record the installed input settings, including parameter 25, before considering changes with the installer. Preserve any window, interlock or other external function. The [relay tests](protocol.md#why-the-power-button-reverts) show why native power control still needs a separate test.
