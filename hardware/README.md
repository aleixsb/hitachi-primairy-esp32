# PRIMAIRY hardware

**Current prototype** · [TX R2 with TLC272CP](primairy-bridge-r2/README.md) includes the schematic, layout, assembly list and yellow test procedure. The R1 files below preserve the earlier divider design.

The [R1 circuit review](../docs/revisio-proxy-r1.md) compares the bench prototype with the two-way proxy. Open the [interactive block map](../docs/proxy-r1.html) locally to see what each group of components does and which positions are omitted.

The [PCB handoff](../docs/pcb-proxy.md) maps the 27–28 December measurements and live confirmation to R1 and records the proxy-first test plan. The [buffered TX bench](../docs/tx-bench.md) used a TLC272CP and applied a FAN order through the blue wire. The R1 transmit links and optional power branches remain subject to the qualification checks below.

The [R1 JLCPCB sourcing copy](primairy-bridge-r1-jlcpcb/README.md) includes the in-stock part numbers and the remaining sourcing decisions. Use its KiCad project when reviewing parts for JLCPCB.

The [routed R1 project](primairy-bridge-r1/README.md) includes the [original checks](primairy-bridge-r1/REVIEW.md). The [offline inspection page](primairy-bridge-r1/inspect.html) shows R1 parts, pins and connected nets.

Open the full project in KiCad 11 with **primairy-bridge-r1/primairy-bridge.kicad_pro**. For a local copy download the release source and keep the project folder intact.
