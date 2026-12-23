"""Regression checks for the six two-channel recordings and guide excerpts."""
import csv
from collections import Counter
from pathlib import Path
import unittest

from kingst import decode

ROOT = Path(__file__).resolve().parent
RECORDINGS = ROOT / "captures" / "kingst"
SAMPLES = ROOT.parent / "docs" / "samples"
FAN = "hitachi-fan-set-01"
POWER = "hitachi-onoff-01-relay"
BOOT = "hitachi-arrencada-01"
RETURN = "hitachi-onoff-02-retorn"
EXPECTED = {
    # valid frames, raw groups
    "kingst-inicial-060": (33, 1),
    "hitachi-repos-50s": (198, 0),
    FAN: (496, 0),
    POWER: (544, 0),
    RETURN: (351, 1),
    BOOT: (880, 24),
}


class Recordings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events = {name: sorted(decode(RECORDINGS / (name + ".kvdat")))
                      for name in EXPECTED}

    def test_inventory(self):
        for name, events in self.events.items():
            raw = sum(kind == "raw" for _, _, kind, _, _ in events)
            self.assertEqual((len(events) - raw, raw), EXPECTED[name], name)

    def test_excerpts(self):
        for sample, recording, windows in (
            ("fan", FAN, [(8798769, 9202719)]),
            ("override", POWER, [(17689367, 18088990), (77700837, 78100332)]),
            ("startup", BOOT, [(246328632, 251421856)]),
        ):
            with (SAMPLES / (sample + ".csv")).open(newline="") as stream:
                rows = csv.DictReader(stream)
                excerpt = [(int(r["time_us"]), int(r["channel"]), r["type"],
                            bytes.fromhex(r["validated_hex"]), bytes.fromhex(r["wire_hex"]))
                           for r in rows]
            self.assertEqual(excerpt, [e for e in self.events[recording]
                                       if any(lo <= e[0] <= hi for lo, hi in windows)], sample)

    def test_commands(self):
        for rec, count in ((FAN, 8), (POWER, 10)):
            events = self.events[rec]
            selections = []
            for i, (t, channel, kind, cmd, _) in enumerate(events):
                if len(cmd) != 29:
                    continue
                self.assertEqual(channel, 1)
                self.assertEqual(events[i + 1][2], "ack")
                when, _, name, status, _ = events[i + 2]
                self.assertEqual(name, "status")
                if rec == FAN:
                    self.assertTrue(293619 <= when - t <= 314741)
                    self.assertEqual(cmd[4:9], status[4:9])
                selections.append((kind, cmd[4], cmd[6], status[4]))
            self.assertEqual(len(selections), count)
            if rec == FAN:
                self.assertEqual([v for k, v, _, _ in selections if k == "fan"],
                                 [0x26, 0x66, 0x46, 0x06])
                self.assertEqual([v for k, _, v, _ in selections if k == "set"],
                                 [0x52, 0x54, 0x54, 0x52])
            else:
                self.assertEqual(Counter((a, b) for k, a, _, b in selections
                                         if k == "power" and a != b),
                                 {(4, 6): 3, (6, 4): 3})

    def test_startup(self):
        events = self.events[BOOT]
        self.assertFalse(any(len(e[3]) == 29 for e in events))
        start = next(e[0] for e in events if e[2] == "startup query")
        self.assertEqual(start, 246328632)
        after = [e for e in events if e[0] >= start]
        self.assertIn(b"Hisense WiredControl has started!\x00",
                      [e[4] for e in after if e[1] == 1])
        self.assertEqual(sum(bool(e[3]) for e in after), 362)
        states = [e[3] for e in after if e[2] == "startup status"]
        self.assertEqual(len(states), 9)
        self.assertEqual([s[7:9] for s in states[:6]], [b"\x00\x00"] * 6)
        self.assertEqual({e[3][4] for e in after if len(e[3]) == 35}, {4})


if __name__ == "__main__":
    unittest.main()
