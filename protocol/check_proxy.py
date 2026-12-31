"""Offline regression checks for the R2 wall test diagnostics."""
import unittest
from pathlib import Path

from kingst import BIT, bursts, channels, decode
from proxy_check import START, compare, wall

ROOT = Path(__file__).resolve().parent / "captures"


class ProxyChecks(unittest.TestCase):
    def test_isolated_blanc(self):
        path = ROOT / "bench/tx-startup-taronja-blanc.kvdat"
        events = sorted(decode(path))
        self.assertEqual(events, [(5962233, 0, "startup query", START, START)])
        self.assertFalse(compare(events, 128)[0])

    def test_mirror_comparison(self):
        src = (10, 0, "startup query", START, START)
        copy = (14, 1, "other", START, START)
        self.assertTrue(compare([src, copy], 128)[0])
        self.assertFalse(compare([], 128)[0])
        self.assertFalse(compare([src, copy], 2)[0])
        self.assertFalse(compare([src, copy, copy], 128)[0])
        self.assertFalse(compare([src, copy[:-1] + (START[:-1],)], 128)[0])

    def test_room(self):
        for name, count in (("hitachi-repos-50s", 25), ("hitachi-arrencada-01", 108)):
            path = ROOT / "kingst" / (name + ".kvdat")
            ends = {(group[0][0], ch): group[-1][0] + 10 * BIT
                    for ch, level, edges, length in channels(path)
                    for group in bursts(level, edges, length)}
            events = sorted(decode(path))
            counts, pairs, longest = wall(events, ends)
            self.assertEqual((counts["ambient query"], len(pairs), longest), (count,) * 3)
            self.assertTrue(all(37 < ms < 112 for _, ms, _ in pairs))
            first = next(i for i, e in enumerate(events) if e[2] == "ambient report")
            del events[first]
            self.assertEqual(len(wall(events, ends)[1]), count - 1)


if __name__ == "__main__":
    unittest.main()
