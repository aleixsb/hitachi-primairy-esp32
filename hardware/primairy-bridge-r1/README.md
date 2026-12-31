# PRIMAIRY bridge · R1

**Routed engineering prototype. Keep off the AC and out of fabrication.** The power source, isolation, signal drive and assembly still need qualification. There is no active bridge firmware in this package.

[Interactive component map](inspect.html) · [Routing](review/routing.png) · [Design checks](REVIEW.md) · [Pin map](pin-map.csv) · [Wiring and population](connections.tsv)

![KiCad assembly view of R1](review/bridge.png)

## Open in KiCad 11

Use the R1 folder. If you have the ZIP, extract the **whole folder** to a local, writable directory outside Google Drive. In KiCad Project Manager use **File → Open Project** and select **primairy-bridge.kicad_pro**. In the project tree open **primairy-bridge.kicad_pcb** for the routed board or **primairy-bridge.kicad_sch** for the root circuit. Keep interface.kicad_sch and processor.kicad_sch alongside it. Standalone PCB Editor opens the .kicad_pcb file directly.

If macOS reports a working-directory error, open the local copy from Project Manager after resolving any unsaved work in the previous editor. Never save an empty canvas over this project. The local browser viewer needs no KiCad, internet or USB connection. It shows footprint positions and net membership. Use the actual PCB for trace geometry.

## Why a second ESP32

The ESP32-2432S028 screen project uses GPIO35 (input only), 22 (shared header pin) and 27 as its convenient spare set. Two UARTs alone need four independent wires. R1 also reserves a relay arm, heartbeat and room probe. Keeping the touchscreen, backlight and console intact favours the dedicated **ESP32-S3-WROOM-1-N8**. Check the [CYD pinout](https://github.com/witnessmenow/ESP32-Cheap-Yellow-Display/blob/main/PINS.md) against the exact board variant.

The CYD is an independent local-network display. R1 proposes only a power cable to it. The bridge should remain in control locally if network communication stops. The earlier CYD listener firmware and independent USB supply experiments are separate from this R1 plan.

## Power and harness

**CN6 from the indoor unit is the sole proposed energy source.** J1 and J2 share ground and +12 V continuously. K1 switches only the data lines. Each new converter branch has its own fuse footprint and series diode. The wall controller's pass-through is upstream of those branches. An incorrect adapter can reverse power at the wall controller.

| Port | Purpose | Connections in pin-number order |
|---|---|---|
| J1 | Indoor unit | 1 GND · 2 +12 V · 3 unit blue · 4 unit yellow |
| J2 | Original HCWA21NEWH | 1 GND · 2 +12 V · 3 wall blue · 4 wall yellow |
| J3 | Optional CYD power, omitted | 1 GND · 2 regulated 5 V out |
| J4 | Bench service only | 1 GND · 2 TX0 out · 3 RX0 in · 4 BOOT · 5 EN |
| J5 | Optional powered room probe | 1 GND · 2 data · 3 3.3 V |

Numbers apply to **new vertical 2.50 mm JST XH headers** and custom adapters. The square pad marks pin 1. J1 and J2 use identical housings. Label both ends so they cannot be confused. Check marking, continuity and mating orientation on the actual harness. Never infer the OEM pin order from wire colour. The recorded installation uses black ground, red supply, blue wall-to-unit and yellow unit-to-wall.

The 12 V label does not establish safety isolation. R1 is **non-isolated**, including J3, J4 and the probe. Have a qualified technician establish the supply reference, isolation and fault protection first. De-energize and verify before wiring. Keep grounded instruments, PC USB and chargers off the installed circuit, including the display. Never defeat protective earth. See [Tektronix measurement safety](https://www.tek.com/en/documents/technical-brief/floating-oscilloscope-measurements-and-operator-protection).

### Default omissions

| Do not populate | Effect |
|---|---|
| F1 | Disconnects the new 3.3 V supply branch. The ESP32 cannot run in this state. |
| F2, D2, C2, U3, J3 | Leaves the 5 V screen branch absent. |
| R1 | Interrupts relay coil power so the relay stays in bypass. |
| R22 and R23 | Leave both trial output dividers disconnected from the changeover contacts. |

With these nine omissions the intended default is **passive bypass only**. Even unpowered, each sense tap adds a nominal 80 kΩ path to ground and the comparator inputs may affect the wire. Verify unpowered loading before any installed trial. The population list is a design reference, never an instruction to populate an untested branch.

## How the two modes work

| State | Blue receive path at the indoor unit | Yellow receive path at the wall |
|---|---|---|
| Bypass, relay released | K1 11–12 from original wall | K1 21–22 from indoor unit |
| Active proxy, future | K1 11–14 from verified bridge blue driver | K1 21–24 from verified bridge yellow driver |
| Replacement, future | Same active blue path, J2 absent | U5 continues to listen to the indoor unit. The wall output has no target. |

R1 uses the [Omron G6K-2P DC12](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g6k.pdf) non-Y terminal layout. The receiving ends are on the commons. U5 always senses the original yellow source and U6 always senses the original blue source. This separates the original and substitute transmitters during active operation. A missing wall controller removes the physical fallback. Opening the relay with R22 or R23 absent would interrupt communication.

| ESP32-S3 GPIO | Signal | Role |
|---|---|---|
| 4 / 5 | RX_UNIT / TX_UNIT | Receive yellow through U5, generate blue toward the unit at TP12 |
| 6 / 7 | RX_WALL / TX_WALL | Receive blue through U6, generate yellow toward the wall at TP13 |
| 8 / 9 | ARM / BEAT | Clear release and periodic trigger for U4 |
| 10 | ROOM_DQ | Local room sensor on J5 |
| 0, 43, 44 | BOOT, TX0, RX0 | Bench boot and console, with EN on J4 |

**Proxy requirements.** Relay changes occur at a qualified quiet boundary. Forward yellow to the wall and blue to the indoor unit using independent receive queues and one transmitter per side. Preserve raw startup traffic, escaping and unknown fields. Only modify a verified frame type, update length and checksum, then escape. Serialize generated requests against forwarded commands. Verify the resulting unit status. An acknowledgement alone does not establish that the unit applied a setting. Preserve the external input on CN16.

**Replacement requirements.** Implement the startup conversation, room-temperature requests and recovery after a power cycle locally. Define failure behaviour for invalid temperatures and absent telemetry. Test loss of Wi-Fi, restart and interrupted frames. A relay returning to an empty J2 cannot restore a controller.

**Guard.** U4 uses ARM to release active-low clear and BEAT to retrigger the [SN74LVC1G123](https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf). With 100 kΩ and 1 µF the design target is roughly 100 ms. Measure the actual timeout and K1 release with D3 installed. A proposed 20 ms heartbeat must depend on healthy local processing. A free-running peripheral output can conceal a crashed proxy. Provide an independent local failure policy for replacement mode.

## Test access

TP1 GND · TP2 +12 V · TP3 unit blue · TP4 unit yellow · TP5 wall blue · TP6 wall yellow · TP7 +3.3 V · TP8 WD_OK · TP9 VREF · TP10 RX_UNIT · TP11 RX_WALL · TP12 test blue · TP13 test yellow.

The electrical and replay results, assembly review and remaining checks are in [REVIEW.md](REVIEW.md).
