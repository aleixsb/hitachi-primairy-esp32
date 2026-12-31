"""Recheck the five noisy D1 windows offline. Never use to count lost queries."""
import re
from pathlib import Path
from zipfile import ZipFile

from kingst import BAUD, BIT, GAP_US, RATE, bursts, trames
from proxy_check import ROOM


def frames(samples, yellow_min_high=None):
    if yellow_min_high is None:
        # Same paired glitch rejection as kingst.channels for physical CH0.
        edges = []
        for t in range(1, len(samples)):
            if samples[t] == samples[t-1]:
                continue
            if edges and t - edges[-1] < 10:
                edges.pop()
            else:
                edges.append(t)
        level = samples[0]
    else:
        # Physical CH1 only. Bridge isolated 1 us lows, then reject short highs.
        s = re.sub(b"(?<=\x01)\x00(?=\x01)", b"\x01", samples)
        edges = [t for m in re.finditer(b"\x01{%d,}" % yellow_min_high, s)
                 for t in m.span() if 0 < m.start() and m.end() < len(s)]
        level = 0
    for group in bursts(level, edges, len(samples)):
        decoded = list(trames(group, 1 / RATE, BAUD, max_gap_bits=GAP_US * BAUD / RATE))
        if len(decoded) != 1:
            continue
        t, frame, _, valid = decoded[0]
        size = len(frame) + frame[1:].count(125) + frame[1:].count(126)
        if valid and group[0][0] == t and size == len(group):
            yield t, group[-1][0] + 10 * BIT, frame


def review():
    archive = Path(__file__).parent / "captures/bench/D1-finestres.zip"
    with ZipFile(archive) as z:
        for folder in sorted({p.split('/')[0] for p in z.namelist()}, key=int):
            blue, yellow = [z.read(f"{folder}/CH{ch}.bin") for ch in (0, 1)]
            replies = [(t, f) for t, _, f in frames(blue)
                       if len(f) == 8 and f[:4] == bytes.fromhex("7e078317")]
            if len(replies) != 1:
                raise ValueError(f"{folder}: expected one validated reply")
            t, frame = replies[0]
            print(int(folder) + t, frame.hex(" "))
            for width in (70, 90, 110):
                qs = [(int(folder) + start, round((t - end) / 1000, 3))
                      for start, end, f in frames(yellow, width) if end <= t and f == ROOM]
                print(f"  {width} us: (query start us, gap ms) {qs}")


if __name__ == "__main__":
    review()
