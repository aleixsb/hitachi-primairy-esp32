# Replay the evidence

[Project](../README.md) · [Wire format](protocol.md) · [Hardware](hardware.md)

Run these commands from the repository root. The recording decoders use Python 3.9+ and the standard library. The reader tests also need a C++17 compiler. Only the photograph experiment requires extra Python packages. All examples work offline.

## Two wires on one clock

KingstVIS identified the connected instrument as **LA2016**, although it was initially described as an LA1010. The final recordings used 1 MS/s, 0.60 V threshold, yellow on CH0 and blue on CH1. The earlier [planning sheet](Hitachi-CYD.pdf) suggested 0.70 V. The following counts are from the actual files.

| Recording | Valid frames | Raw groups | What to look for |
| --- | ---: | ---: | --- |
| [First capture](../protocol/captures/kingst/kingst-inicial-060.kvdat) | 33 | 1 | 25 statuses, four room exchanges |
| [Idle, 50 s](../protocol/captures/kingst/hitachi-repos-50s.kvdat) | 198 | 0 | 148 statuses, 25 room exchanges |
| [FAN and SET](../protocol/captures/kingst/hitachi-fan-set-01.kvdat) | 496 | 0 | 366 statuses, 57 room exchanges, eight commands and eight ACKs |
| [Power and relay OFF](../protocol/captures/kingst/hitachi-onoff-01-relay.kvdat) | 544 | 0 | Ten power commands and ten ACKs |
| [Relay ON](../protocol/captures/kingst/hitachi-onoff-02-retorn.kvdat) | 351 | 1 | Power change without a wall command |
| [Supply interruption and restart](../protocol/captures/kingst/hitachi-arrencada-01.kvdat) | 880 | 24 | Startup exchanges, ASCII and non-framed bursts |
| **Total** | **2,502** | **26** | Raw groups are excluded from valid counts |

```sh
python3 -B protocol/kingst.py protocol/captures/kingst/hitachi-arrencada-01.kvdat
python3 -B protocol/kingst.py protocol/captures/kingst/hitachi-fan-set-01.kvdat --csv > /tmp/primairy-fan.csv
python3 -B protocol/check_kingst.py
```

The last command checks all six recordings, verifies the three extracts against the source bytes and timestamps, and tests command outcomes and startup. Expect four passing tests. [Decoder](../protocol/kingst.py) · [Checks](../protocol/check_kingst.py)

| CSV field | How to read it |
| --- | --- |
| `time_us` | First start bit, microseconds from capture start |
| `channel` | 0 = unit, 1 = wall |
| `type` | Message classification, or `raw` for unvalidated groups |
| `validated_hex` | Logical bytes after unescaping and checking length and sum. Empty for raw groups |
| `wire_hex` | UART bytes including escape pairs, before frame validation |

Open the short extracts directly on GitHub. [FAN](samples/fan.csv) shows one command with surrounding states. [Override](samples/override.csv) contains **two separate windows**, one for each direction of relay conflict. [Startup](samples/startup.csv) covers the first query through the first normal status.

### Decoder assumptions

The reader targets the bundled KingstVIS 3.6.6 two-channel file layout. It reads transition times, removes pulses shorter than 10 µs in pairs and samples inverted 8N1 at bit centres. A group ends at a gap of at least 2,500 µs between byte starts. A full group must match exactly one frame to count as valid. Non-framed groups are preserved for review.

The first relay OFF status at 52.236829 s has a 1,652 µs gap between the second and third byte starts. That exceeds the scope decoder's usual 12-bit limit. The Kingst decoder widens this window while retaining the same frame validation. A raw group can be a capture boundary fragment or genuine boot traffic. A matching sum cannot establish that the unit acted on a command.

## One wire at a time

The [ZOYI CSVs](../protocol/captures) contain sample times in seconds and CH1 in exported volts. The filenames refer to the wall's TX or RX. The traces are separate recordings with independent trigger times. Use the Kingst files for response delays.

```sh
python3 -B protocol/decodifica.py --llindar 0.70 protocol/captures/nivells/tx-connectat-x10.csv
python3 -B protocol/decodifica.py protocol/captures/rx_06.csv protocol/captures/rx_07.csv
```

The first command recovers the README waveform, `7E 07 83 17 DC 02 7F 01`, from the corrected capture. The chart uses the decoder's centred moving average of about 15 µs. Byte boundaries are spaced ten fitted bit periods apart from the first start bit. The other command shows the 23 → 22 °C SET change at constant room temperature. See [probe scale correction](hardware.md#why-the-original-scope-reading-was-013-v) before interpreting older exports.

```sh
c++ -std=c++17 -Wall -Wextra protocol/prova.cpp -o /tmp/primairy-prova
python3 -B protocol/prova.py > /tmp/primairy-frames.txt
/tmp/primairy-prova < /tmp/primairy-frames.txt
```

Expected results for the 34 numbered CSVs and one diagnostic file are **62 complete frames**. These comprise 40 statuses, six queries, four room reports and 12 commands. The six [scale checks](../protocol/captures/nivells) are separate. The [Python tests](../protocol/prova.py) sweep five thresholds per direction, reject 9,600 baud and corrupt a checksum byte. The [C++ tests](../protocol/prova.cpp) exercise the listener and reproduce the 12 complete commands with the [offline model](../protocol/model_tx.h).

- [TX 04](../protocol/captures/tx_04.csv) ends after 21 command bytes. The decoder returns exit code 1 when run on it alone.
- [TX 14](../protocol/captures/tx_14.csv) contains a valid room report followed by only 14 command bytes. Count the report only.
- [Diagnostic](../protocol/captures/diagnostic.csv) records a loose ground and approximately 50 Hz interference. Exclude it from signal-level estimates.

## Recovering a packet from an oscilloscope photograph

| Complete room report, IMG_0779 | Partial packet, IMG_0781 |
| --- | --- |
| ![Scope photograph showing the full short transmission](images/IMG_0779.jpg) | ![Scope photograph showing a section of a longer transmission](images/IMG_0781.jpg) |

With Pillow and NumPy installed in a Python environment, run the following command on the included full-resolution images.

```sh
python3 -B protocol/foto_0779.py docs/images/IMG_0779.jpg docs/images/IMG_0781.jpg
```

The [image reader](../protocol/foto_0779.py) uses the photographed grid to compensate for perspective. It samples the yellow trace at several thresholds. The coordinates are specific to these images. Cropping or resizing changes the experiment.

- In IMG_0779, 38 edges yield `7E 07 83 17 C7 02 6A 01`. The sum is `0x016A` and `0x02C7` is 711, giving **21.1 °C**.
- IMG_0781 yields `00 00 00 00 00 38 68 00 00 2C`. The repeated `38 68` is consistent with the tail of a long command. Without a header and full checksum, the command cannot be identified.

The photographs are independent historical evidence. Their packets are excluded from both the scope and Kingst totals.

## Inline proxy

Run from the repository root with Python 3, a C++17 compiler and Node.js. These tests run offline and send no commands.

```sh
python3 -B protocol/check_kingst.py
python3 -B protocol/check_proxy.py
python3 -B protocol/check_proxy_live.py
python3 -B protocol/check_nodemcu.py
node protocol/check_card.cjs
```

The [live replay](../protocol/check_proxy_live.py) verifies the four separate CSV windows, the controller startup text and four command → ACK → status sequences. Packet numbers are assigned as the logger completes a record. The two UARTs can overlap. The millisecond timestamp is the first observed byte, while confirmation uses the completion of the status. The [firmware test](../protocol/check_nodemcu.py) compiles the encoder, logger and control lambdas extracted from the shipped YAML. It compares 30 captured commands, three synthetic commands and 2,502 valid frames and simulates failures. It does not exercise the ESP32 UART driver or real-time scheduling.

Build both ESPHome source archives from the tagged checkout with `python3 -B protocol/package_esphome.py 0.4.0 /tmp/primairy-release`. The file list is explicit. Wi-Fi settings, API keys, compiled firmware and local ESPHome build files are excluded.
