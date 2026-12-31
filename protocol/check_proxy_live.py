"""Replay anonymised ESPHome wire logs, including a real controller restart."""
import csv
from pathlib import Path
import unittest

SAMPLES = Path(__file__).resolve().parents[1] / "docs" / "samples"


def read(suffix):
    with (SAMPLES / f"proxy-0.2.0{suffix}.csv").open(newline="") as stream:
        return list(csv.DictReader(stream))


class ProxyLive(unittest.TestCase):
    def test_wire(self):
        for suffix, total, requests, replies in [("", 53, 7, 6), ("-second", 49, 7, 6),
                                                ("-reset", 50, 3, 3), ("-control", 61, 6, 5)]:
            rows = read(suffix)
            self.assertEqual(len(rows), total)
            self.assertEqual(sum(r["type"] == "ROOM?" for r in rows), requests)
            self.assertEqual(sum(r["type"] == "ROOM" for r in rows), replies)
            for i, row in enumerate(rows):
                self.assertEqual(int(row["packet"]), int(rows[0]["packet"]) + i)
                w = bytes.fromhex(row["wire_hex"])
                self.assertEqual(int(row["size"]), len(w))
                if row["type"] == "RAW":
                    continue
                p = w.replace(b"\x7d\x5d", b"\x7d").replace(b"\x7d\x5e", b"\x7e")
                self.assertEqual(p[:2], bytes([126, len(p)-1]))
                self.assertEqual(sum(p[1:-2]), int.from_bytes(p[-2:], "little"), row["packet"])

    def test_restart_and_commands(self):
        rows = {int(r["packet"]): r for s in ("-reset", "-control") for r in read(s)}
        def packet(i):
            return bytes.fromhex(rows[i]["wire_hex"])
        self.assertEqual(packet(1408), b"Hisense WiredControl has started!\x00")
        for i, path, op, before, after in [
            (1439, "WALL>AC", 0x11, (6, 86), (38, 86)),
            (2285, "WALL>AC", 0x12, (38, 88), (38, 86)),
            (2298, "WALL>AC", 0x12, (38, 86), (38, 84)),
            (2324, "HA>AC", 0x12, (38, 84), (38, 88)),
        ]:
            self.assertEqual(rows[i]["path"], path)
            self.assertEqual(packet(i)[2:4], bytes([1, op]))
            self.assertEqual(tuple(packet(i)[4:7:2]), after)
            self.assertEqual(packet(i+1), bytes.fromhex("7e04808400"))
            for k, expected in ((i-1, before), (i+2, after)):
                self.assertEqual(rows[k]["path"], "AC>WALL")
                self.assertEqual(packet(k)[1:4], bytes([34, 1, 2]))
                self.assertEqual(tuple(packet(k)[4:7:2]), expected)


if __name__ == "__main__":
    unittest.main()
