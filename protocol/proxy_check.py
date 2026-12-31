#!/usr/bin/env python3
"""Offline diagnostics for two-channel, 1 MS/s Kingst captures. No device I/O."""
import argparse
from collections import Counter
from pathlib import Path

from kingst import BIT, bursts, channels, decode

START = bytes.fromhex("7E 06 03 00 00 09 00")
ROOM = bytes.fromhex("7E 06 03 17 00 20 00")


def compare(events, max_delay_us):
    """Match raw wire bursts in order, even when CH1 gets a different type label."""
    sides = [[(t, wire) for t, ch, _, _, wire in events if ch == channel]
             for channel in (0, 1)]
    if not sides[0] or len(sides[0]) != len(sides[1]):
        return False, f"burst counts CH0={len(sides[0])}, CH1={len(sides[1])}"
    delays = []
    for (t, a), (u, b) in zip(*sides):
        if a != b or not -1 <= u - t <= max_delay_us:
            return False, f"first difference at {t} us: {a.hex(' ')} / {b.hex(' ')}, dt={u-t} us"
        delays.append(u - t)
    return True, f"{len(delays)} matching bursts, start delay {min(delays)}..{max(delays)} us"


def wall(events, ends):
    """Describe consecutive transactions. Do not infer a wall timeout or FE."""
    counts = Counter(e[2] for e in events)
    pairs, streak, longest = [], 0, 0
    for i, (t, ch, kind, frame, _) in enumerate(events):
        if ch != 0 or frame != ROOM:
            continue
        if i + 1 < len(events):
            u, side, reply, data, _ = events[i+1]
            if side == 1 and reply == "ambient report" and len(data) == 8 and u >= ends[t, ch]:
                temp = (int.from_bytes(data[4:6], 'little') - 500) / 10
                pairs.append((t, (u - ends[t, ch]) / 1000, temp))
                streak += 1
                longest = max(longest, streak)
                continue
        streak = 0
    return counts, pairs, longest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["pulse", "mirror", "wall"])
    parser.add_argument("file", type=Path)
    parser.add_argument("--max-delay-us", type=int, default=5000,
                        help="mirror comparison window, not a Hitachi limit")
    parser.add_argument("--swap-channels", action="store_true",
                        help="map physical CH1 to the source and CH0 to the reply or copy")
    args = parser.parse_args()
    events = sorted(decode(args.file, swap_channels=args.swap_channels))
    ends = {}
    for ch, level, edges, length in channels(args.file):
        groups = list(bursts(level, edges, length))
        print(f"CH{ch}: {length/1e6:.6f} s, initial={level}, "
              f"{sum(t < length for t in edges)} transitions before end, {len(groups)} bursts")
        for group in groups:
            logical_channel = 1 - ch if args.swap_channels else ch
            ends[group[0][0], logical_channel] = group[-1][0] + 10 * BIT
    if args.mode != "wall":
        ok, message = compare(events, 128 if args.mode == "pulse" else args.max_delay_us)
        if args.mode == "pulse":
            ok = ok and [frame for _, ch, _, frame, _ in events if ch == 0] == [START]
        print(("MATCH" if ok else "CHECK"), message)
        return 0 if ok else 1
    counts, pairs, longest = wall(events, ends)
    print(dict(counts))
    print(f"Adjacent room pairs {len(pairs)}/{counts['ambient query']}, longest run {longest}")
    if pairs:
        delays = [d for _, d, _ in pairs]
        temps = [c for _, _, c in pairs]
        print(f"Query end to reply start {min(delays):.2f}..{max(delays):.2f} ms, "
              f"room {min(temps):.1f}..{max(temps):.1f} C")
    print("Inspect FE, display, voltage and any gaps separately. Counts alone do not qualify hardware.")
    return 0 if pairs else 1


if __name__ == "__main__":
    raise SystemExit(main())
