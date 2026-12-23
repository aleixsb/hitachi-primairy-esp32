#!/usr/bin/env python3
"""Comprova la descodificació i envia els vectors vàlids al lector C++."""
import sys
from pathlib import Path

from decodifica import estat_unitat, filtra, llegeix, trames, uart


def prova(path):
    _, raw, dt = llegeix(path, "CH1")
    v = filtra(raw, dt)
    def valida(llindar, baud):
        octets = list(uart(v, dt, llindar, baud))
        return [arr for _, arr, _, valid in trames(octets,dt,baud) if valid]
    rx = path.name.startswith("rx_")
    centre = 0.10 if rx else 0.07
    ref = valida(centre, 7800)
    if path.name == "diagnostic.csv":
        assert not ref
        print("Interferència descartada correctament.", file=sys.stderr)
        return
    if path.name == "tx_04.csv":
        # L'oscil·loscopi va retenir només la primera part del missatge.
        partial = bytes(b for i, b in uart(v, dt, 0.07, 7800))
        assert not ref and len(partial) == 21
        assert partial[:9] == bytes.fromhex("7E 1C 01 12 26 00 54 CF 02")
        print("tx_04 descartada correctament com a parcial.", file=sys.stderr)
        return
    assert ref, path
    if path.name in ("tx_01.csv", "tx_02.csv"):
        assert ref == [bytes.fromhex("7E 07 83 17 D4 02 77 01")]
    if path.name == "tx_06.csv":
        assert ref == [bytes.fromhex("7E 07 83 17 DC 02 7F 01")]
    if path.name in ("tx_03.csv","tx_05.csv"):
        assert len(ref) == 1 and len(ref[0]) == 29
        assert ref[0][6] == (0x56 if path.name == "tx_03.csv" else 0x54)
    fan = {"tx_07": 0x66, "tx_08": 0x46, "tx_09": 0x06, "tx_10": 0x26}
    if path.stem in fan:
        target = fan[path.stem]
        assert ref == [bytes([0x7e, 0x1c, 1, 0x11, target, 0, 0x54, 0xdc, 2])
                       + bytes(14) + bytes([0x38, 0x68, 0, 0, target, 2])]
    ordres = {
        "tx_11": ("06 32 00 56 DD 02", "Automàtic", "alta"),
        "tx_12": ("06 2A 00 60 DD 02", "Fred", "alta"),
        "tx_13": ("06 0E 00 56 DD 02", "Deshumidificació", "automàtica"),
        "tx_15": ("11 62 00 56 DE 02", "Ventilació", "mitjana"),
        "tx_16": ("06 66 00 54 DE 02", "Calefacció", "mitjana"),
        "tx_17": ("11 26 00 54 DF 02", "Calefacció", "alta"),
    }
    if path.stem in ordres:
        prefix, mode, speed = ordres[path.stem]
        assert len(ref) == 1 and len(ref[0]) == 29
        assert ref[0][3:9] == bytes.fromhex(prefix)
        assert estat_unitat(ref[0][4], tx=True) == (mode, speed)
    if path.stem == "tx_14":
        assert ref == [bytes.fromhex("7E 07 83 17 DD 02 80 01")]
        raw_bytes = bytes(b for _, b in uart(v, dt, centre, 7800))
        assert raw_bytes[8:] == bytes.fromhex("7E 1C 01 06 22 00 56 DD 02 00 00 00 00 00")
    if rx:
        consulta = bytes.fromhex("7E 06 03 17 00 20 00")
        estat = bytes.fromhex("7E 22 01 02 26 00 54 D4 02 00 00 00 00 01 00 00 81 1D "
                              "00 00 00 00 00 80 00 00 00 00 89 A9 59 48 80 E7 04")
        estat23 = bytes.fromhex("7E 22 01 02 26 00 56 D8 02 00 00 00 00 01 00 00 81 2B "
                                "00 00 00 00 00 80 00 00 00 00 89 A9 59 48 8B 06 05")
        retorn22 = bytes.fromhex("7E 22 01 02 26 00 54 D8 02 00 00 00 00 01 00 00 81 24 "
                                 "00 00 00 00 00 80 00 00 00 00 89 A9 59 48 87 F9 04")
        expected = {"rx_01": [estat], "rx_02": [estat]*2, "rx_03": [estat],
                    "rx_04": [estat]*6, "rx_05": [estat, consulta]+[estat]*6+[consulta]+[estat]*4,
                    "rx_06": [estat23, consulta], "rx_07": [retorn22]}
        if path.stem in expected:
            assert ref == expected[path.stem], path
        else:
            assert all(len(b) == 35 or b == consulta for b in ref), path
        # Etiquetes anotades a partir dels canvis al comandament de paret.
        proves = {
            "rx_08": (0x26, "Calefacció", "alta"),
            "rx_09": (0x66, "Calefacció", "mitjana"),
            "rx_10": (0x46, "Calefacció", "baixa"),
            "rx_11": (0x06, "Calefacció", "automàtica"),
            "rx_12": (0x1E, "Automàtic", "automàtica"),
            "rx_13": (0x0A, "Fred", "automàtica"),
            "rx_14": (0x0E, "Deshumidificació", "automàtica"),
            "rx_15": (0x22, "Ventilació", "alta"),
            "rx_16": (0x62, "Ventilació", "mitjana"),
            "rx_17": (0x26, "Calefacció", "alta"),
        }
        if path.stem in proves:
            states = [b for b in ref if len(b) == 35]
            assert states and all((b[4], *estat_unitat(b[4])) == proves[path.stem] for b in states)
            if path.stem == "rx_17":
                assert states[0][6:9] == bytes.fromhex("54 DC 02")
            if path.stem in ("rx_09", "rx_12"):
                assert states[0][32] == 0x7e
                assert b'\x7d\x5e' in bytes(b for _, b in uart(v, dt, centre, 7800))
    llindars = (0.06, 0.08, 0.10, 0.12, 0.14) if rx else (0.03, 0.05, 0.07, 0.09, 0.11)
    for llindar in llindars:
        assert valida(llindar, 7800) == ref, (path, llindar)
    assert not valida(centre, 9600), path
    for frame in ref:
        # L'últim byte forma part de la suma, fins i tot si el baix és correcte.
        payload = frame[1:-1] + bytes([frame[-1] ^ 1])
        bad = b'\x7e' + payload.replace(b'\x7d', b'\x7d\x5d').replace(b'\x7e', b'\x7d\x5e')
        assert not next(trames(list(enumerate(bad)), 10/7800, 7800))[3]
        print(frame.hex(" "))


if __name__ == "__main__":
    for path in sorted(Path(__file__).parent.glob("captures/*.csv")):
        prova(path)
    print("Llindars comprovats. Cap trama vàlida a 9600 Bd.", file=sys.stderr)
