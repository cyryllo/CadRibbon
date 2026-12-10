#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
"""Prawdziwe zdarzenia myszy przez serwer X (rozszerzenie XTest) – jak fizyczna mysz.
Qt dorabia do nich zdarzenia, których nie ma przy symulacji w Qt (np. QContextMenuEvent).

    xinput.py click X Y [PRZYCISK]        klik (1 lewy, 2 środkowy, 3 prawy)
    xinput.py drag X Y DX DY [PRZYCISK]   przeciągnięcie z wciśniętym przyciskiem

Wymaga python-xlib (run_tests.sh tworzy dla niego środowisko w katalogu cache).
"""
import sys
import time

from Xlib import X, display
from Xlib.ext import xtest


def main():
    d = display.Display()
    cmd = sys.argv[1]
    x, y = int(sys.argv[2]), int(sys.argv[3])
    xtest.fake_input(d, X.MotionNotify, x=x, y=y)
    d.sync()
    time.sleep(0.05)
    if cmd == "click":
        button = int(sys.argv[4]) if len(sys.argv) > 4 else 1
        xtest.fake_input(d, X.ButtonPress, button)
        d.sync()
        time.sleep(0.08)
        xtest.fake_input(d, X.ButtonRelease, button)
    elif cmd == "drag":
        dx, dy = int(sys.argv[4]), int(sys.argv[5])
        button = int(sys.argv[6]) if len(sys.argv) > 6 else 1
        xtest.fake_input(d, X.ButtonPress, button)
        d.sync()
        for i in range(1, 9):
            time.sleep(0.03)
            xtest.fake_input(d, X.MotionNotify, x=x + dx * i // 8, y=y + dy * i // 8)
            d.sync()
        time.sleep(0.05)
        xtest.fake_input(d, X.ButtonRelease, button)
    d.sync()


if __name__ == "__main__":
    main()
