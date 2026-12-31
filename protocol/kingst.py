#!/usr/bin/env python3
"""Read the project's two-channel KingstVIS 3.6.6 files offline, at 1 MS/s."""
import argparse
import csv
import sys
from bisect import bisect_right
from collections import Counter
from pathlib import Path

from decodifica import trames


RATE = 1_000_000
BAUD = 7800
BIT = RATE / BAUD
# A valid status packet in the OFF test contains a 1,652 us inter-start gap.
GAP_US = 2500
TYPES = {
    (0, "7e048084"): "ack",
    (0, "7e060300"): "startup query",
    (1, "7e068300"): "startup response",
    (0, "7e060317"): "ambient query",
    (1, "7e078317"): "ambient report",
    (0, "7e220103"): "startup status",
    (0, "7e220102"): "status",
    (1, "7e1c0101"): "power",
    (1, "7e1c0106"): "mode",
    (1, "7e1c0111"): "fan",
    (1, "7e1c0112"): "set",
}


def channels(path):
    # The bundled layout has a settings XML section, then a 41-byte header
    # and two digital blocks of 5-byte little-endian transition timestamps.
    _, _, data = path.read_bytes().partition(b"</settings>")
    if not data.startswith(b"\nkvdat") or int.from_bytes(data[17:25], "little") != RATE:
        raise ValueError(f"{path}: expected a 1 MS/s KingstVIS recording")
    duration = int.from_bytes(data[9:17], "little")
    offset = 41
    for channel in (0, 1):
        header = data[offset:offset+16]
        if len(header) != 16 or header[:5] != b"##D\x00" + bytes([channel]) or header[5] > 1:
            raise ValueError(f"{path}: missing digital block for CH{channel}")
        count = int.from_bytes(header[8:16], "little")
        offset += 16
        end = offset + count * 5
        if end > len(data):
            raise ValueError(f"{path}: truncated CH{channel}")
        edges = []
        previous = -1
        for pos in range(offset, end, 5):
            edge = int.from_bytes(data[pos:pos+5], "little")
            if not previous <= edge <= duration:
                raise ValueError(f"{path}: invalid edge time on CH{channel}")
            previous = edge
            # Suppress short pulses in pairs to preserve the original polarity.
            if edges and edge - edges[-1] < 10:
                edges.pop()
            else:
                edges.append(edge)
        yield channel, header[5], edges, duration
        offset = end


def bursts(initial, edges, duration):
    """Sample each inverted 8N1 byte at bit centres and group adjacent bytes."""
    group = []
    for position in range(initial, len(edges), 2):
        t = edges[position]
        if t + 9.5 * BIT >= duration:
            break
        if group and t - group[-1][0] < 9.5 * BIT:
            continue
        levels = [initial ^ (bisect_right(edges, t + (j + 0.5) * BIT) % 2)
                  for j in range(10)]
        if levels[0] != 1 or levels[9] != 0:
            continue
        if group and t - group[-1][0] >= GAP_US:
            yield group
            group = []
        value = sum((1 - levels[j+1]) << j for j in range(8))
        group.append((t, value))
    if group:
        yield group


def decode(path, swap_channels=False):
    for channel, initial, edges, duration in channels(path):
        if swap_channels:
            channel = 1 - channel
        for group in bursts(initial, edges, duration):
            raw = bytes(b for _, b in group)
            frames = list(trames(group, 1 / RATE, BAUD, max_gap_bits=GAP_US * BAUD / RATE))
            if len(frames) == 1:
                start, frame, _, valid = frames[0]
                wire_len = len(frame) + frame[1:].count(0x7d) + frame[1:].count(0x7e)
                if valid and start == group[0][0] and wire_len == len(raw):
                    name = TYPES.get((channel, frame[:4].hex()), "other")
                    yield start, channel, name, frame, raw
                    continue
            # Retain fragments, ASCII and non-7E startup traffic for inspection.
            yield group[0][0], channel, "raw", b"", raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    parser.add_argument("--csv", action="store_true", help="emit timestamped rows to stdout")
    args = parser.parse_args()
    events = sorted(decode(args.capture))
    if args.csv:
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(["time_us", "channel", "type", "validated_hex", "wire_hex"])
        for t, channel, name, frame, raw in events:
            writer.writerow([t, channel, name, frame.hex(" ").upper(), raw.hex(" ").upper()])
    else:
        counts = Counter(name for _, _, name, _, _ in events)
        print(f"{args.capture.name}: {len(events) - counts['raw']} valid frames")
        for name, count in sorted(counts.items()):
            print(f"{count:5}  {name}")


if __name__ == "__main__":
    main()
