#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
"""Ślad stosu ostatniej awarii FreeCAD z nazwami funkcji (bez symboli debugowania).

Użycie: python3 tests/crash_stack.py [PID]
Bierze `coredumpctl info`, a adresy z bibliotek Flatpaka (/app, /usr) zamienia na najbliższe
symbole z `nm` (eksportowane i lokalne). Dla AppImage ścieżki są już prawdziwe.
"""
import re
import subprocess
import sys


def flatpak_dir(ref):
    return subprocess.run(["flatpak", "info", "--show-location", ref], capture_output=True, text=True).stdout.strip()


def main():
    args = ["coredumpctl", "info", "--no-pager"] + (sys.argv[1:2] or ["FreeCAD"])
    info = subprocess.run(args, capture_output=True, text=True).stdout
    app = flatpak_dir("org.freecad.FreeCAD")
    runtime = subprocess.run(["flatpak", "info", "--show-runtime", "org.freecad.FreeCAD"],
                             capture_output=True, text=True).stdout.strip()
    rt = flatpak_dir(runtime) if runtime else ""
    cache = {}
    for line in info.splitlines():
        m = re.match(r"\s*#(\d+)\s+0x[0-9a-f]+ (.*?) \((\S+) \+ (0x[0-9a-f]+)\)", line)
        if not m:
            if line.strip().startswith(("Timestamp", "Signal", "Executable", "Stack trace")):
                print(line.strip())
            continue
        num, name, path, off = m.group(1), m.group(2), m.group(3), int(m.group(4), 16)
        real = path
        if path.startswith("/app/") and app:
            real = app + "/files/" + path[5:]
        elif path.startswith("/usr/") and rt and "flatpak" in info:
            real = rt + "/files/" + path[5:]
        if real not in cache:
            syms = []
            for flag in (["-D"], []):
                out = subprocess.run(["nm", "-C", "--defined-only"] + flag + [real], capture_output=True, text=True).stdout
                for row in out.splitlines():
                    parts = row.split(" ", 2)
                    if len(parts) == 3:
                        try:
                            syms.append((int(parts[0], 16), parts[2]))
                        except ValueError:
                            pass
            cache[real] = sorted(syms)
        best = None
        for addr, sym in cache[real]:
            if addr <= off:
                best = (addr, sym)
            else:
                break
        where = "%s +0x%x" % (best[1][:110], off - best[0]) if best else name
        print("#%-3s %-28s %s" % (num, path.rsplit("/", 1)[-1][:28], where))


if __name__ == "__main__":
    main()
