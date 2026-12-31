#!/usr/bin/env python3
"""Read or arm a ZOYI running OpenOSC through its macOS USB serial port."""

import argparse
import csv
import os
from pathlib import Path
import select
import sys
import termios
import time
import tty


def read_reply(port):
    """Read one SCPI line or IEEE 488.2 binary block with its final LF."""
    received = bytearray()
    deadline = time.monotonic() + 8
    while time.monotonic() < deadline:
        timeout = max(0, deadline - time.monotonic())
        if not select.select([port], [], [], timeout)[0]:
            break
        chunk = os.read(port, 32768)
        if not chunk:
            break
        received.extend(chunk)
        if received[0] != ord("#"):
            if received.endswith(b"\n"):
                return bytes(received).strip()
            continue
        if len(received) < 2:
            continue
        digits = int(chr(received[1]))
        offset = 2 + digits
        if len(received) < offset:
            continue
        size = int(received[2:offset])
        if len(received) > offset + size:
            return bytes(received[offset:offset + size])
    raise TimeoutError(f"Incomplete SCPI reply ({len(received)} bytes)")


def write_ch1_csv(frame, output):
    header, channel, codes = frame.split(b"\n", 2)
    label, fmt, kind, count, _, xinc, xorigin, xref, yinc, yorigin, yref = (
        channel.decode("ascii").split(",")
    )
    if not header.endswith(b",1") or (label, fmt, kind) != ("CHAN1", "0", "0"):
        raise ValueError("Expected one raw channel. Enable only CH1 on the scope.")
    if len(codes) != int(count) or not codes:
        raise ValueError("Incomplete CH1 record")
    xinc, xorigin, xref, yinc, yorigin, yref = map(
        float, (xinc, xorigin, xref, yinc, yorigin, yref)
    )
    with output.open("x", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["time_s", "CH1_V"])
        for index, code in enumerate(codes):
            seconds = xorigin + (index - xref) * xinc
            volts = (code - yref - yorigin) * yinc
            writer.writerow([f"{seconds:.9g}", f"{volts:.7g}"])
    print(f"{output}: {count} samples")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("device", help="macOS call-out port, e.g. /dev/cu.usbmodem1402")
    action = parser.add_subparsers(dest="action", required=True)
    action.add_parser("status", help="identify the instrument and read its settings")
    action.add_parser("arm", help="arm a single acquisition using the current trigger")
    capture = action.add_parser("capture", help="export the held CH1 frame without rearming")
    capture.add_argument("output", type=Path)
    args = parser.parse_args()
    port = os.open(args.device, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    prior = termios.tcgetattr(port)
    try:
        tty.setraw(port, termios.TCSANOW)
        settings = termios.tcgetattr(port)
        settings[4] = settings[5] = termios.B115200
        termios.tcsetattr(port, termios.TCSANOW, settings)

        def send(command):
            os.write(port, (command + "\n").encode("ascii"))

        def query(command):
            send(command)
            return read_reply(port)

        identity = query("*IDN?")
        print(identity.decode("ascii"), flush=True)
        if not identity.startswith(b"OpenOSC,"):
            raise ValueError("The serial port did not identify itself as OpenOSC")
        if args.action == "arm":
            send("SING")
        state = query("TRIG:STAT?")
        print(f"Trigger {state.decode('ascii')}", flush=True)
        if args.action == "status":
            print(f"CH1 probe factor {query('CHAN1:PROB?').decode('ascii')}")
        if args.action == "capture":
            if state not in (b"STOP", b"TD"):
                raise ValueError("Wait for the triggered capture to complete")
            send("WAV:POIN 0")
            write_ch1_csv(query("WAV:FRAM?"), args.output)
    finally:
        termios.tcsetattr(port, termios.TCSANOW, prior)
        os.close(port)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, termios.error) as error:
        sys.exit(f"OpenOSC: {error}")
