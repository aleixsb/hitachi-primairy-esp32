#!/usr/bin/env python3
"""Descodificació passiva de CSV d'OpenOSC Panel. No obre cap port sèrie."""

import argparse
import csv
import math
import statistics
from pathlib import Path


def llegeix(path, canal):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = csv.reader(f)
        head = next(rows)
        it, iv = head.index("time_s"), head.index(canal + "_V")
        t, v = zip(*((float(row[it]), float(row[iv])) for row in rows if row))
    if len(t) < 20 or not all(map(math.isfinite, t + v)):
        raise ValueError("Registre incomplet o no numèric")
    dt = (t[-1] - t[0]) / (len(t) - 1)
    if dt <= 0 or any(abs(x - t[0] - i * dt) > dt * 0.45 for i, x in enumerate(t)):
        raise ValueError("Cal mostreig uniforme en segons")
    return t, v, dt


def filtra(v, dt):
    # Mitjana mòbil centrada de ~15 µs per eliminar pics estrets.
    r = round(7.5e-6 / dt)
    s = [0.0]
    for x in v:
        s.append(s[-1] + x)
    n = len(v)
    return [(s[min(n, i+r+1)] - s[max(0, i-r)]) /
            (min(n, i+r+1) - max(0, i-r)) for i in range(n)]


def uart(v, dt, llindar, baud):
    # UART invertida. Inici alt, vuit bits LSB primer i parada baixa.
    bit = 1 / (baud * dt)
    if bit < 6:
        raise ValueError("Calen almenys sis mostres per bit")
    i = 1
    while i + round(9.5 * bit) < len(v):
        if v[i-1] < llindar <= v[i]:
            levels = [v[i + round((j + 0.5) * bit)] >= llindar for j in range(10)]
            if levels[0] and not levels[9]:
                b = sum((not levels[j+1]) << j for j in range(8))
                yield i, b
                i += round(9.5 * bit)
                continue
        i += 1


def trames(octets, dt, baud, max_gap_bits=12):
    for i, (_, b) in enumerate(octets[:-1]):
        if b != 0x7E:
            continue
        n = octets[i+1][1] + 1
        if n < 5:
            continue
        # La longitud compta els bytes lògics. RX 09 conté 7D 5E per a 7E.
        logical = bytearray([0x7e])
        starts = [octets[i][0]]
        esc = False
        for start, raw in octets[i+1:i+2*n]:
            if raw == 0x7e or not 9.4 < (start-starts[-1])*dt*baud < max_gap_bits:
                break
            starts.append(start)
            if esc:
                if raw not in (0x5e, 0x5d):
                    break
                raw ^= 0x20
                esc = False
            elif raw == 0x7d:
                esc = True
                continue
            logical.append(raw)
            if len(logical) == n:
                break
        if len(logical) != n:
            continue
        arr = bytes(logical)
        # Pendent dels temps d'inici de byte en funció del número de bit.
        center = (len(starts)-1) / 2
        periode = dt * sum((j-center)*(x-starts[0]) for j,x in enumerate(starts)) / (
            10 * sum((j-center)**2 for j in range(len(starts))))
        yield starts[0], arr, periode, sum(arr[1:-2]) == int.from_bytes(arr[-2:], "little")


MODES = {0x02: "Ventilació", 0x06: "Calefacció", 0x0A: "Fred",
         0x0E: "Deshumidificació", 0x1E: "Automàtic"}
VELOCITATS = {0x00: "automàtica", 0x20: "alta", 0x40: "baixa", 0x60: "mitjana"}
ORDRES = {0x06: "MODE", 0x11: "FAN", 0x12: "SET"}


def estat_unitat(codi, tx=False):
    base = codi & 0x9F
    mode = MODES.get(base, "Desconegut")
    if tx and base == 0x12:
        mode = "Automàtic"
    return mode, VELOCITATS[codi & 0x60]


def interpreta(arr):
    if arr[1:4] == bytes.fromhex("07 83 17"):
        temp = int.from_bytes(arr[4:6], "little") / 10 - 50
        return f"Informe del comandament · ambient estimat {temp:.1f} °C"
    if arr[1:3] in (b"\x1c\x01", b"\x18\x01", b"\x22\x01"):
        origen = {0x1C: "TX del comandament", 0x18: "Ordre candidata Hisense",
                  0x22: "Estat de la unitat"}[arr[1]]
        temp = int.from_bytes(arr[7:9], "little") / 10 - 50
        mode, vel = estat_unitat(arr[4], tx=arr[1] == 0x1C)
        setpoint = (f"SET {arr[6]/2-20:g} °C" if mode not in ("Ventilació", "Desconegut")
                    else "sense SET aplicable")
        camp = ORDRES.get(arr[3], "camp") if arr[1] == 0x1C else "camp"
        return (f"{origen} · {camp} 0x{arr[3]:02X} · estat 0x{arr[4]:02X} · {mode} · "
                f"velocitat {vel} · {setpoint} · ambient estimat {temp:.1f} °C")
    if arr[1:4] == bytes.fromhex("06 03 17"):
        return "Consulta de la unitat · possible petició de temperatura ambient"
    if arr[1:3] == bytes.fromhex("04 80"):
        return "Possible confirmació de la unitat"
    return "Tipus desconegut"


def analitza(path, canal="CH1", llindar=None, baud=7800):
    t, raw, dt = llegeix(path, canal)
    v = filtra(raw, dt)
    if llindar is None:
        # Un percentil alt conserva una ràfega curta en una captura llarga.
        a = sorted(v)
        llindar = (a[len(a)//1000] + a[-1-len(a)//1000]) / 2
    octets = list(uart(v, dt, llindar, baud))
    print(f"{path.name} · {len(t)} mostres · {1/dt/1000:.1f} kSa/s · llindar {llindar:.4f} V")
    ok = 0
    for ini, arr, p, valid in trames(octets, dt, baud):
        suma = int.from_bytes(arr[-2:], "little")
        print(f"  {t[ini]*1000:+.3f} ms  {arr.hex(' ').upper()}  · suma 0x{suma:04X} {'OK' if valid else 'INCORRECTA'}")
        if valid:
            ok += 1
            extra = arr[1:].count(0x7e) + arr[1:].count(0x7d)
            if extra:
                print(f"  {len(arr)+extra} bytes físics · {len(arr)} després de desfer els escapes")
            seg = raw[ini:ini+round((len(arr)+extra)*10*p/dt)]
            baix, alt = [statistics.median(x for x in seg if (x >= llindar) == estat)
                         for estat in (False, True)]
            print(f"  {p*1e6:.2f} µs/bit · {1/p:.0f} Bd · nivells {baix:.4f} / {alt:.4f} V")
            print("  " + interpreta(arr))
    # L'última ordre pot quedar tallada encara que abans hi hagi un informe sencer.
    for i, (start, b) in reversed(list(enumerate(octets[:-1]))):
        if b != 0x7E:
            continue
        n = octets[i+1][1] + 1
        if n > len(octets)-i:
            partial = bytes(x[1] for x in octets[i:])
            print(f"  {t[start]*1000:+.3f} ms  Trama parcial ({len(partial)}/{n} bytes). Sense validar.")
            print(f"  {partial.hex(' ').upper()}")
        break
    if not ok:
        print("  Cap trama vàlida. Octets candidats:", bytes(x[1] for x in octets[:60]).hex(" "))
    return ok


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("fitxers", nargs="+", type=Path)
    cli.add_argument("--canal", choices=["CH1", "CH2"], default="CH1")
    cli.add_argument("--llindar", type=float, help="Volts al CSV")
    cli.add_argument("--baud", type=float, default=7800)
    args = cli.parse_args()
    if not 0 < args.baud < float("inf"):
        cli.error("Velocitat no vàlida")
    resultats = [analitza(p, args.canal, args.llindar, args.baud) for p in args.fitxers]
    raise SystemExit(0 if all(resultats) else 1)
