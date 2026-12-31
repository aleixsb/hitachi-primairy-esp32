# R1 design checks

**Verdict — incomplete for fabrication and field use.** The saved layout passes Konnect's routing gate. Only offline design checks have been performed. No physical tests, production files or bridge firmware are included.

## Results on the saved project

| Check | Result |
|---|---|
| Konnect | Full workflow through routing, draft off. Schematic, placement and routed-board reward 1.0. No ERC waivers or relaxed board rules. |
| KiCad 11 electrical check | [0 errors and 0 warnings](review/erc.txt). The native report includes the project's ignored checks. |
| Independent XML check | 65 electrical references, 185 pins, values, populated MPN fields and nine DNP flags matched [connections.tsv](connections.tsv). K1 commons, both bypass pairs and the continuous power pair checked. |
| Placement | 69 footprints including 4 NPTH holes and 13 pad-only test points. 86 × 60 mm, top entry, M3 centres 78 × 52 mm apart. 3.2 mm holes are 4 mm from each adjacent edge, leaving 2.4 mm of material. Reserve the actual mating plug and cable bend height. |
| Route | Manual supplies, then Freerouting 2.6.0 and manual via corrections through Konnect. 282 straight segments and 50 routing vias. [KiCad DRC](review/drc.txt) shows zero error-severity findings and zero unconnected pads. |
| Board warnings | Two clipped U1 silkscreen segments at its intended antenna overhang. U1 also differs from the installed RF_Module library. Number, shape, position, size, rotation, type and drill agree for 62 pad or paste features, including 12 footprint-integrated holes. The exact source of the library warning is unresolved. Review the full footprint before refreshing it. |
| Parity warnings | 17 differences in exclusion from placement files on H1–H4 and TP1–TP13. These are mechanical holes and bare test pads. Footprint IDs match. Explicitly accepted in Konnect. Native KiCad still reports the metadata differences as warnings. |
| Limitations | Konnect has no creepage check. The schematic uses automatic label placement. Check labels visually against the pin table. C5, C6 and C11 have no printed reference due to space. See the [map](inspect.html). |

## Measurements and what remains uncertain

The six Kingst files from the AC project yield **2,502 valid frames and 26 undecoded groups** at 7,800 baud, inverted 8N1 with a low physical idle. There are five estimated opposing-direction overlaps in startup using nominal stop times. [Replay results](review/replay.txt) cover 299 room replies (37.06–111.25 ms after query end), 18 commands (37.28 ms duration) and 18 ACK starts (20.48–39.65 ms after command end). These are observed examples. A full command stored before forwarding already adds about 37 ms, so validate latency in both directions. No software or relay response was measured here.

**Power.** U2 supplies 3.3 V. U3 is an omitted 5 V screen branch. With an illustrative 550 mA load at 3.3 V, a 0.5 V path drop, 85% efficiency, 12 V in and a 1,315 Ω relay coil, the additional current works out to 185.7 mA for electronics plus 8.7 mA for the coil. Adding a hypothetical 300 mA at 5 V brings this to **347.9 mA plus the original wall load**. Inrush, cable loss, radio peaks, ripple and tolerance still need measurement. Neither a converter rating nor a fuse establishes CN6 capacity.

The two 500 mA fast fuse choices are unpopulated placeholders. [TRACO TSR 1, p. 2](https://www.tracopower.com/products/tsr1.pdf) lists slow-blow 1.25 A and 1.6 A recommendations for these modules. Source current, fault energy, inrush and cable protection must be reconciled before selecting any fuse. Do not increase them to those ratings automatically. Check the original controller plus both additional branches under worst-case load. If the rail lacks margin, keep the affected branches absent and revisit power conservation within the single-source requirement.

**Receive.** R10/R11 provide about 0.30 V reference. R12/R13 and R14/R15 multiply the signal by 33/80. The nominal line crossing is 0.727 V. The [TLV7031](https://www.ti.com/lit/ds/symlink/tlv7031.pdf) is a push-pull comparator. The 0.625–0.833 V estimate in bench.py assumes 1% dividers, ±3% supply and a ±25 mV error scenario. This is a sensitivity study. Check hysteresis, leakage, noise, cable delay and unpowered behaviour physically. C9 gives roughly 0.91 ms reference time constant. Qualify startup blanking and the GPIO0 and EN reset sequence.

**Transmit.** Blue was measured near 1.326 V while connected. The tentative 2.21 V yellow swing depends on an unconfirmed ×10 probe correction. The R18/R19 and R20/R21 test dividers would produce 1.32 and 2.20 V under ideal unloaded conditions. A 1 kΩ load lowers those to 0.825 and 1.320 V. **Do not bridge R22 or R23.** Identify source topology, current in each direction, loaded signal levels, endpoint thresholds and idle bias. New drivers may be required. Also verify the actual relay contact load against [Omron's low-current guidance, p. 3](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g6k.pdf), including contact reliability at low current.

## Layout evidence

The four-layer reference is [JLC04161H-7628](https://jlcpcb.com/features/4-layer-pcb), 35 µm outer and 15.2 µm inner copper. The provisional dielectric thicknesses are 0.2104 / 1.065 / 0.2104 mm. The radio overhang follows the [ESP32-S3 module drawing](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) and [antenna placement guidance](https://documentation.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html). The rule area extends 21.05 mm past the board. The actual module projects 6.05 mm. Keep metal, wiring and enclosure hardware away from it.

[Top copper](review/top.png) · [Ground](review/ground.png) · [Power](review/power.png) · [Bottom copper](review/bottom.png) · [Both outer layers](review/routing.png)

| Check | Result | Evidence |
|---|---|---|
| Reference-plane continuity | INCOMPLETE | In1.Cu solid GND, zero tracks on either plane. UART0 stays on F.Cu. Several slow lines change layers. KiCad fills show 22 nets with local gaps, longest 1.50 mm. Confirm actual edges, return currents on the In2 power reference and cable EMI. |
| Decoupling current loop | INCOMPLETE | C1, C2, C4-C7, C10 and C11 have individual adjacent ground vias. U1 supply directly connects C5 with 0.70 mm track. C6/C7 tie to power plane. Actual capacitor effective values under bias and assembly unverified. |
| Switching-regulator hot loop | N/A | Sealed TRACO TSR 1 module switch, magnetics and feedback loop internal. No board switch node. External filter C1/C2 inputs and rails still require transient testing. |
| Thermal path | INCOMPLETE | U1 pad 41 to GND with twelve 0.20 mm plated thermal holes. Verify pad attachment, assembly, power and environmental derating. |
| Current capacity | INCOMPLETE | +12V J1 to J2 24.33 mm, 1.00 mm external, no vias. 35 um Cu at 50 C estimated 13.4 mV at hypothetical 1 A. Branches 0.70 mm. 3V3 plane and 0.7 mm at U1, 0.30-0.50 mm local low-current taps. Rail transient loads, voltage limits, via plating and ambient not qualified. |
| Differential-pair geometry | N/A | No USB or other differential pairs routed. |
| Antenna keepout | PASS | U1 overhang 6.05 mm, footprint rule area 48 x 21 mm all copper layers beyond y=69.95. Four KiCad layer views and board_verify antenna_clearance pass. Maintain external 15 mm clearance. |
| Board-edge emissions | INCOMPLETE | No exposed switched or RF traces. Outer copper review shows wall pass-through at x=102.4, UART0 inside board. No edge stitching installed. Environment, emissions and harness tests outstanding. |
| Ground stitching | N/A | One continuous In1 ground area. No separated pours. Power returns use dedicated vias. |
| Via-in-pad | INCOMPLETE | 50 routed vias checked against pads, none in SMD pads after rework. U1 embedded thermal holes are part of its footprint. Assembly treatment and paste check pending. |
| Test access | PASS | 13 top test pads and vertical J4 UART0 unblocked on open board. No external power input on J4. Verify cable and probe reach physically. |
| Crystal layout | N/A | Inside module. No board oscillator. |

The 12 V drop estimate uses copper resistivity of 1.72 × 10⁻⁸ Ω·m at 20 °C and 0.393%/°C, excluding connectors and ground. The 0.70 mm branches screen at about 1.85 A for 10 °C rise by the external IPC-2221 estimate. These calculations do not qualify the harness, supply or assembled board.

## Before releasing a board

1. Confirm the adapter drawings, both power polarities, cable and mounting clearances. Establish safe isolation, maximum CN6 current and fault protection. Check ESD and transients. The present design has no isolated boundary or validated cable surge suppression.
2. Review exact manufacturer land patterns and package suffixes against [pin-map.csv](pin-map.csv), including the non-Y relay, XH fits and module thermal pad. Confirm stencil, hole treatment, bias derating and power ratings. Thirty populated capacitor/resistor references lack ordering codes. Treat the TSV as an assembly intent list.
3. On an isolated simulator, verify passive continuity with no power, absence of unintended loading, supply start, receiver timing and all fault states. Test firmware against recordings. Exercise watchdog failure, contact bounce, relay dropout and reset before considering active output hardware.
4. Qualify the drivers with representative dummy loads. Validate both directions, room replies, cold start, timeouts, command arbitration and loss of the original wall controller independently. Keep the hardware links open while these issues remain.
5. Recheck the revised schematic, board, physical layout and manufacturer process. Release requires engineering review of all incomplete rows.

## Reproduce the offline checks

Run these in the R1 folder with KiCad 11 on PATH. The optional replay command requires this folder to be in the original AC repository under hardware, alongside the protocol directory at repository root.

```sh
kicad-cli sch erc --severity-all -o erc.txt primairy-bridge.kicad_sch
kicad-cli sch export netlist --format kicadxml -o net.xml primairy-bridge.kicad_sch
python3 check_nets.py net.xml
kicad-cli pcb drc --refill-zones --all-track-errors --schematic-parity --severity-all -o drc.txt primairy-bridge.kicad_pcb
python3 bench.py --screen-ma 300
python3 bench.py --screen-ma 300 --replay
```

The portable package omits manufacturer PDFs, captures, project history and Konnect caches. Source documents are linked from the pin map. KiCad ships the standard libraries used here.
