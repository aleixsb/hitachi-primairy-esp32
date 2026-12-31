# HCWA21NEWH wire protocol

[Project](../README.md) · [Hardware](hardware.md) · [Replay the data](reproduce.md) · [Lab notebook](../protocol/README.md)

All directions are from the **wall controller** at J2. CH0 is yellow, from the indoor unit to the wall (RX). CH1 is blue, from the wall to the unit (TX). These channel numbers apply to the original simultaneous Kingst recordings. The [R2 bench tests](proxy-r2.md) use different probe assignments per test. The ZOYI used CH1 for either wire on separate runs.

## Inline proxy results

In the [restart log](samples/proxy-0.2.0-reset.csv) packet 1408 contains the controller startup text and 1439–1441 show a local FAN command, ACK and updated status. The [control log](samples/proxy-0.2.0-control.csv) contains SET packets 2285 and 2298 from the wall and 2324 from Home Assistant. Each uses opcode `12`. The target byte changes to `56`, `54` and `58` respectively. The next 35-byte status reports 23, 22 and 24 °C. The identical short ACK cannot identify the command or confirm the value by itself.

## Serial format

The decoder uses **7,800 baud, inverted 8N1**. The line idles low, a high start bit precedes eight data bits sent least significant bit first, then a low stop bit. A physical low represents logical 1 during data. Measured bit periods were around 128.6 µs on blue and 127.1 µs on yellow. 7,800 is a working setting for both streams. The nominal clock is unknown.

1. Start a new frame at an unescaped `7E`. An unexpected delimiter restarts the reader.
2. After that delimiter, replace `7D 5D` with `7D` and `7D 5E` with `7E`, including in the checksum. Reject other escape pairs.
3. Count logical bytes from index zero, including the delimiter. A complete frame has `b[1] + 1` bytes.
4. Sum every byte from the length through the last payload byte. Compare `sum(b[1:-2])` with `b[-2] + 256*b[-1]`. A partial packet is never a confirmed command.

For example, the [first room report after startup](samples/startup.csv) uses nine bytes on the wire and eight in the decoder.

```text
wire      7E 07 83 17 DB 02 7D 5E 01
logical   7E 07 83 17 DB 02 7E    01
```

The sum is `0x017E` and the temperature is 23.1 °C. The [50 mV/div recording](../protocol/captures/nivells/tx-50mv-x1.csv) contains the other escape, `7D 5D`. In [RX 09](../protocol/captures/rx_09.csv), the escaped byte is data at index 32.

## Message catalogue

| Sender | Logical bytes | Bytes from index 0 | Interpretation |
| --- | ---: | --- | --- |
| Unit | 7 | `7E 06 03 17 00 20 00` | Request room temperature |
| Wall | 8 | `7E 07 83 17` … | Room temperature in bytes 4–5 |
| Unit | 35 | `7E 22 01 02` … | Normal status |
| Wall | 29 | `7E 1C 01 01` … | Power button |
| Wall | 29 | `7E 1C 01 06` … | Change mode |
| Wall | 29 | `7E 1C 01 11` … | Change fan selection |
| Wall | 29 | `7E 1C 01 12` … | Display or change SET |
| Unit | 5 | `7E 04 80 84 00` | Acknowledgement (ACK) |
| Unit | 7 | `7E 06 03 00 00 09 00` | Startup query |
| Wall | 7 | `7E 06 83 00 00 89 00` | Startup response |
| Unit | 35 | `7E 22 01 03` … | Startup status |

At rest, status repeats roughly every 300 ms. A room query interrupts this rhythm roughly every two seconds. In the [50-second recording](../protocol/captures/kingst/hitachi-repos-50s.kvdat) all 25 queries have replies starting 47.6–117.6 ms after the query starts. These timings describe the original controller. Protocol timeouts remain unknown.

## Reading a command

Here is the complete [first FAN command](samples/fan.csv) at 8.894289 s. Indices in the left column are decimal. The bytes are hex.

```text
 0   7E 1C 01 11 26 00 52 D7 02
 9   00 00 00 00 00 00 00 00 00 00 00 00 00 00
23   38 68 00 00 1F 02
```

| Index | Meaning in this command | Interpretation |
| --- | --- | --- |
| 0–2 | `7E 1C 01` | 29 logical bytes |
| 3 | `11` | FAN button |
| 4 | `26` | Heat with three bars |
| 5 | `00` | Unknown |
| 6 | `52` | SET = 82 / 2 − 20 = 21 °C |
| 7–8 | `D7 02` | Room = (727 − 500) / 10 = 22.7 °C |
| 9–22 | Fourteen zeros | Unknown |
| 23–26 | `38 68 00 00` | Repeated in the captured commands. Meaning unknown |
| 27–28 | `1F 02` | Sum = `0x021F` |

The 35-byte unit status shares the state and temperature offsets at 4, 6 and 7–8. Its checksum is at 33–34. Bytes 17, 23, 28 and 32 vary in status packets. Their meanings are still open.

**SET and room temperature are independent.** In [RX 06](../protocol/captures/rx_06.csv) and [RX 07](../protocol/captures/rx_07.csv), bytes 6–8 change from `56 D8 02` to `54 D8 02`. The target drops from 23 to 22 °C while the room stays at 22.8 °C. The four SET presses in the dual-channel test sent 21, 22, 22, 21 °C. The first press of each pair repeated the existing setting.

### Decoding byte 4

Use `b[4] & 0x60` for fan selection. The remaining value `b[4] & 0x9F` includes power. The following mode observations were made while enabled.

| Selection | Fan bits | Heat example | Fan-only example |
| --- | --- | --- | --- |
| Flashing fan, automatic | `00` | `06` | Unverified |
| One bar, low | `40` | `46` | Unverified |
| Two bars, medium | `60` | `66` | `62` |
| Three bars, high | `20` | `26` | `22` |

| Mode | TX after removing fan bits | RX after removing fan bits | Notes |
| --- | --- | --- | --- |
| Fan only | `02` | `02` | Ignore the retained SET byte. TX 14 is partial, TX 15 confirms the state |
| Heat | `06` | `06` | All four selections observed |
| Cool | `0A` | `0A` | 28 °C in this test |
| Dry | `0E` | `0E` | The controller selected automatic fan |
| Automatic climate | `12` | `1E` | Separate observations. The mapping needs a paired test |

Automatic climate (triangle with A) and automatic fan (flashing blades) are independent. The bars express a selection. Actual RPM and compressor load are unknown. See the [icon-by-icon observations](../protocol/README.md) for all sample IDs.

## Request, acknowledgement and resulting state

```mermaid
sequenceDiagram
    participant Wall as Wall controller
    participant Unit as Indoor unit
    Unit->>Wall: 8.798769 s · Heat, automatic fan (06)
    Wall->>Unit: 8.894289 s · FAN, three bars (11 26)
    Unit->>Wall: 8.958621 s · ACK (+64.332 ms)
    Unit->>Wall: 9.202719 s · Heat, three bars (26)
```

In all eight FAN and SET exchanges, the first normal status after each command matched bytes 4–8. It started 293.619–314.741 ms after the start of the command. The wall started transmitting 44–65 ms after the estimated end of the preceding status. The unit began its ACK 25–39 ms after the estimated end of the request. [FAN exchange](samples/fan.csv) · [Full session](../protocol/captures/kingst/hitachi-fan-set-01.kvdat)

### Why the power button reverts

The [relay test](../protocol/captures/kingst/hitachi-onoff-01-relay.kvdat) held heat, automatic fan and SET 21 °C. All ten power commands received the same ACK. Six conflicted with the external input.

| External input | Wall request | Next reported state | Conflicts |
| --- | --- | --- | ---: |
| ON | OFF (`04`) | ON (`06`) | 3 |
| OFF | ON (`06`) | OFF (`04`) | 3 |

The wall display reverted after about five seconds. [Two extracted exchanges](samples/override.csv) show why software should wait for fresh unit status before reporting success. The only transition to OFF in that recording occurred at 52.236829 s when the relay changed. In the [return test](../protocol/captures/kingst/hitachi-onoff-02-retorn.kvdat), the unit reported ON at 65.883003 s with no wall command.

The differing bit is `0x02` in this configuration. Its meaning in other modes and native control with external priority disabled still need confirmation. ON means the unit is enabled. Compressor activity cannot be inferred from this bit.

## Cold start with relay OFF

The [complete capture](../protocol/captures/kingst/hitachi-arrencada-01.kvdat) includes 88.633 s from the first valid query after power returned. Time zero below is that query at **246.328632 s**. Neither channel recorded the supply rail. The [startup extract](samples/startup.csv) includes raw traffic alongside frames.

| Elapsed time | From | Observation |
| --- | --- | --- |
| 0–1.899 s | Unit | 14 startup queries in groups of 11 and 3 |
| 1.021–1.679 s | Unit | 12 bursts of `FC 31 00 00 00 10 15 00` |
| 1.091 s | Wall | ASCII `Hisense WiredControl has started!` followed by `00` |
| 1.276–1.759 s | Wall | Nine isolated `88` bytes |
| 1.877 and 1.979 s | Wall | Two valid startup responses |
| 2.299–4.794 s | Unit | Nine startup statuses. The first six have room bytes `00 00`, treated as pending |
| 3.895 and 3.950 s | Both | First room query and reply, 23.1 °C |
| 5.093 s | Unit | First normal status |

All 362 valid post-return frames include 43 room queries and 43 responses in total. The unit stayed OFF throughout the post-return status stream. Before the cut, status changed to OFF at 8.934 s and back to ON at 115.280 s. There is **no decoded 29-byte wall command anywhere in this recording**. The cause of the earlier ON transition remains unknown. The clean return captures the startup sequence we needed. No repeat is required to document it.

The startup text and short packets support comparison with the [Hisense YXC-A01U protocol](https://github.com/amroessam/hisense-aud-18cx4sll1-yxc-a01u-ac-esphome-controller/blob/main/PROTOCOL.md). That reference describes 25-byte commands. These captures contain 29. The [Hitachi adapter reference in the lab notes](../protocol/README.md) distinguishes the PRIMAIRY controller port from H-Link. Neither the boot string nor the connector label establishes interchangeability.

## Commands generated by the ESP32

The [ESP32 FAN bench capture](samples/esp32-fan-bench.csv) contains a complete 29-byte request generated by ESPHome, decoded by OpenOSC before the transmitter was connected to the indoor unit. With the original blue transmitter disconnected and the ESP32 connected to the indoor unit, the yellow status subsequently confirmed three to two bars in heating mode. Firmware 2.1.0 also confirmed a SET change and a transition to fan-only mode and back. [Electrical setup and verified controls](pcb-proxy.md#exemple-reproduïble-i-firmware)

The proxy design preserves both sides of the startup and room-temperature exchanges, including the original wall sensor reply. The timed captures are a starting point for forwarding tests. The total delay through both proxy directions and any timeout margins still require hardware measurement. [Proxy arbitration and PCB tests](pcb-proxy.md#reenviament-injecció-i-sensor-original)
