"""Offline screening calculations for the bridge. No GPIO or serial access."""
import argparse
from itertools import product
from pathlib import Path
import sys

def replay():
    """Time to end of stop bit, based on the last actual start in each burst."""
    root = Path(__file__).resolve().parent.parent.parent
    data = root / "protocol"
    counts, raw, overlap, room, ack, durations = 0, 0, [], [], [], []
    files = sorted((data / "captures/kingst").glob("*.kvdat"))
    if not files or not (data / "kingst.py").is_file():
        raise SystemExit("Replay requires the AC repository with protocol/kingst.py and captures.")
    sys.path.insert(0, str(data))
    from kingst import BAUD, BIT, bursts, channels, decode
    for path in files:
        ends = {(group[0][0], ch): group[-1][0] + 10 * BIT
                for ch, level, edges, length in channels(path)
                for group in bursts(level, edges, length)}
        events = sorted(decode(path))
        assert len(ends) == len(events)
        last_end = [0, 0]
        for i, (start, ch, kind, frame, wire) in enumerate(events):
            end = ends[start, ch]
            if last_end[1-ch] > start:
                overlap.append((path.stem, start, min(last_end[1-ch], end) - start))
            last_end[ch] = end
            if kind == "raw":
                raw += 1
                continue
            counts += 1
            if len(frame) == 29:
                durations.append((end-start)/1000)
            if i + 1 == len(events):
                continue
            next_start, _, next_kind, *_ = events[i+1]
            if (kind, next_kind) == ("ambient query", "ambient report"):
                room.append((next_start - end)/1000)
            if len(frame) == 29 and next_kind == "ack":
                ack.append((next_start - end)/1000)
    print(f"{len(files)} captures, {counts} valid frames, {raw} raw groups at {BAUD} baud")
    for name, times in (("Room turnaround", room), ("Command duration", durations),
                        ("Command end to ACK start", ack)):
        if times:
            print(f"{name} (n={len(times)}): {min(times):.2f} to {max(times):.2f} ms")
    print("Opposing bursts overlapping, with nominal final stop time:")
    for name, start, duration in overlap:
        print(f"  {name} at {start/1e6:.6f} s, {duration/1000:.3f} ms")


def receiver():
    # Screening envelope, not a guaranteed threshold across temperature.
    # Combine independent 1% resistors, ±3% supply and ±(8+17) mV comparator.
    thresholds = []
    for a, b, c, d, rail, error in product((.99, 1.01), (.99, 1.01), (.99, 1.01),
                                          (.99, 1.01), (.97, 1.03), (-.025, .025)):
        ref = 3.3 * rail * 10*b / (100*a + 10*b)
        thresholds.append((ref + error) * (47*c + 33*d) / (33*d))
    print(f"Line threshold nominal {0.3*80/33:.3f} V, scenario "
          f"{min(thresholds):.3f} to {max(thresholds):.3f} V")
    for label, top, bottom in (("blue", 1500, 1000), ("yellow", 1000, 2000)):
        values = [3.3 / (1 + top/bottom + top/load)
                  for load in (float("inf"), 10000, 1000)]
        print(f"Test {label}, ideal GPIO, open/10k/1k loads: "
              + "/".join(f"{v:.3f}" for v in values) + " V")


def power(vin, bridge_ma, screen_ma, efficiency, drop):
    if not 0 < efficiency <= 1 or min(bridge_ma, screen_ma, drop) < 0 or vin <= drop:
        raise ValueError("Check scenario inputs")
    supply = vin - drop
    if supply < 4.75 or supply > 36 or (screen_ma and supply < 6.5):
        raise ValueError("Outside converter input range")
    idle = 3.3 * bridge_ma / (supply * efficiency)
    coil = 1000 * supply / 1315
    display = 5 * screen_ma / (supply * efficiency)
    print("Illustrative additional current at CN6. Add the actual wall load if fitted.")
    print(f"{vin:g} V, {drop:g} V assumed path loss, {efficiency:.0%} conversion.")
    print(f"Bridge {idle:.1f} mA + active relay {coil:.1f} mA "
          f"+ screen {display:.1f} mA = {idle+coil+display:.1f} mA.")
    print("Excludes inrush, ripple and transients. This does not rate CN6.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vin", type=float, default=12)
    parser.add_argument("--bridge-ma", type=float, default=550, help="3V3 scenario")
    parser.add_argument("--screen-ma", type=float, default=0, help="5V scenario")
    parser.add_argument("--efficiency", type=float, default=.85)
    parser.add_argument("--drop", type=float, default=.5)
    parser.add_argument("--replay", action="store_true")
    args = vars(parser.parse_args())
    if args.pop("replay"):
        replay()
    receiver()
    power(**args)
