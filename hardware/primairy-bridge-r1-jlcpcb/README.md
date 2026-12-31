# PRIMAIRY R1 JLCPCB sourcing

Open [primairy-bridge.kicad_pro](primairy-bridge.kicad_pro) in KiCad 11. This sourcing copy preserves the routed R1 layout and assembly defaults. The original R1 design remains available in its own folder.

[JLCPCB sourcing list](JLCPCB-sourcing.csv) has one line per electrical component that could be purchased. It records the manufacturer, part number, assigned LCSC number, stock, Basic or Extended status, package and catalog link. Stock is the quantity returned by JLCPCB’s public parts search on 26 December 2026 at 19:38 UTC. Confirm availability for the board quantity and assembly service before submitting an order.

- **42 of 43 FIT positions** have an in-stock catalog match. FIT here describes the existing schematic population intent.
- **7 of 9 DNP positions** have catalog numbers for future reference. All nine DNP flags are unchanged.
- The 49 assignments use 23 distinct catalog numbers. The 30 previously unspecified fitted capacitor and resistor positions now have MPNs. There are also four non-plated mounting holes and 13 bare test pads with no purchased component.
- Yageo 0805 1% resistors match the intended nominal values. The selected Murata 0805 capacitors are X7R, with 50 V for 100 nF, 25 V for 1 µF and 16 V for 10 µF. Verify effective C6/C7 capacitance under bias and confirm timing capacitance for the watchdog in bench testing.
- J1, J2, J3, J4, J5, K1, U2 and U3 are through-hole footprints. Confirm JLCPCB’s through-hole assembly availability and insertion orientation for the selected order. The stock report cannot certify placement service for a specific order.

## Parts without an applied JLCPCB number

| References | Original | JLCPCB findings and alternatives |
|---|---|---|
| U2 | Traco TSR 1-2433 | [C5455553](https://jlcpcb.com/partdetail/TRACOPOWER-TS_R12433/C5455553) showed 8 in stock and the expected 3.3 V, 1 A, SIP-3 specs, with ambiguous ordering text **TS R1-2433**. Confirm the label and datasheet with the supplier before treating it as the original. [C7365648](https://jlcpcb.com/partdetail/TRACOPOWER-TSRN_12433/C7365648) showed 2 in stock. This Traco **TSRN 1-2433** is a candidate with matching 2.54 mm pitch and +Vin/GND/+Vout in the [manufacturer drawing](https://www.tracopower.com/products/tsrn1.pdf). Different switching frequency and transient behavior require bench checks. [YLPTEC C53183919](https://jlcpcb.com/partdetail/YLPTEC-TSR_12433/C53183919) showed 849 in stock but is from a different manufacturer and specifies a 6 V minimum input. For an exact part, [order the specified Traco from TME](https://www.tme.com/us/en-us/details/tsr1-2433/dc-dc-converters/traco-power/tsr-1-2433/) and fit it separately. |
| F1, F2 | Littelfuse 0466.500NR | Exact [C206988](https://jlcpcb.com/partdetail/Littelfuse-0466500NR/C206988) showed 0. [C151133](https://jlcpcb.com/partdetail/Littelfuse-0466500NRHF/C151133) showed 179,830. The Littelfuse 0466.500NRHF is in the same 466 family and matches the 1206 package, 500 mA, 63 V and fast-acting specification. Both fuses stay DNP. Final ratings still depend on source capacity, fault energy and inrush. |

## Checks

Konnect and KiCad report zero ERC errors, zero DRC errors and zero unconnected pads. The original 3 board and 17 footprint metadata warnings remain. The native netlist matches the original pin-to-net connectivity, all 49 LCSC numbers match between schematic and PCB, and Konnect reported the same copper revision. See the [ERC report](erc.txt) and [DRC report](drc.txt).

This project and CSV are for sourcing and engineering review. The previous R1 electrical qualification items remain, including 12 V capacity, isolation, signal drive and final land-pattern review.
