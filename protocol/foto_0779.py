#!/usr/bin/env python3
"""Reconstrueix una trama de la foto IMG_0779, feta a 1 ms/div.

Ús: python3 foto_0779.py IMG_0779.jpg [IMG_0781.jpg]
El JPEG s'obté amb heif-convert, sense retallar ni reescalar la foto.
Requereix Pillow i NumPy. Només s'analitzen els píxels de la foto original.
"""
import sys
import numpy as np
from PIL import Image


def flancs(path, fraccio, parcial=False):
    with Image.open(path) as img:
        if img.size != (3024, 4032):
            raise ValueError("S'espera el fotograma vertical de 3024 × 4032 píxels")
        a = np.asarray(img)
    # Dues línies verticals de quadrícula separades 6 ms. Coordenades
    # relatives al punt (220,1420). S'interpola per compensar la inclinació.
    if parcial:
        # IMG_0781. Dues línies separades 5 ms, coordenades a mitja escala.
        y = np.arange(135,445)
        esquerra = 635 + (y-38)*4/555
        dreta = 1019 - (y-38)*14/555
        t = np.arange(-7400,7600)
        x = np.rint(esquerra[:,None]+(dreta-esquerra)[:,None]*t/5000).astype(int)
        rgb = a[1300+y[:,None]*2, 300+2*x, :]
    else:
        y = np.arange(425, 990)
        esquerra = 365 + (y-184) * (412-365) / (1412-184)
        dreta = 1353 + (y-154) * (1395-1353) / (1369-154)
        t = np.arange(-1200, 9650)
        x = np.rint(esquerra[:, None] + (dreta-esquerra)[:, None] * t/6000).astype(int)
        rgb = a[1420+y[:, None], 220+x, :]
    groc = ((rgb[:, :, 0] > 167) & (rgb[:, :, 1] > 168)).mean(axis=0)
    canvis = np.diff((groc > fraccio).astype(int))
    inici = np.where(canvis == 1)[0]+1
    fi = np.where(canvis == -1)[0]+1
    centres = [np.average(t[i:j], weights=groc[i:j]) for i,j in zip(inici,fi) if j-i > 6]
    return np.array([c for c in centres if parcial or c > -980])  # exclou el marc esquerre


def recupera(x, parcial=False):
    # La durada nominal s'ha contrastat amb els CSV de CH1.
    amplades = np.rint(np.diff(x)/128.6).astype(int)
    # Línia inicialment baixa. Després de l'últim flanc es veu repòs baix.
    if parcial:
        # El primer flanc baixa. Descartem la parada i l'últim byte incomplet.
        bits = "".join(str((i+1) % 2)*n for i,n in enumerate(amplades))[1:]
        bits = bits[:len(bits)//10*10]
    else:
        bits = "".join(str(i % 2)*n for i,n in enumerate(amplades)) + "1"
    if len(bits) % 10 or any(bits[i:i+10:9] != "01" for i in range(0, len(bits), 10)):
        raise ValueError("Inici o parada incompatibles amb 8N1 invertit")
    data = bytes(int(bits[i+1:i+9][::-1],2) for i in range(0,len(bits),10))
    if parcial:
        return data
    if data[0] != 126 or len(data) != 1+data[1] or sum(data[1:-2]) != int.from_bytes(data[-2:], "little"):
        raise ValueError("Capçalera, longitud o suma incorrecta")
    return data


if __name__ == "__main__":
    for frac in [0.50, 0.60, 0.70, 0.80]:
        x = flancs(sys.argv[1], frac)
        print(f"{frac:.0%} · {len(x)} flancs · {recupera(x).hex(' ').upper()} · suma OK")
    if len(sys.argv) > 2:
        for frac in [0.50, 0.65]:
            x = flancs(sys.argv[2], frac, parcial=True)
            print(f"{frac:.0%} · fragment · {recupera(x, True).hex(' ').upper()} · sense suma verificable")
