# -*- coding: utf-8 -*-
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
# CadRibbon: FreeCAD wykonuje ten plik przy starcie interfejsu.
# Sama wstążka instaluje się, gdy okno główne jest już gotowe (cadribbon_ui.boot).


def _cadribbon_crash_log():
    """Przy awarii (SIGSEGV itp.) Python dopisze ślad wywołań do <UserAppData>/CadRibbon/awaria.log –
    pozwala ustalić, czy w awarii brał udział kod dodatku. Nic nie robi, dopóki nie ma awarii."""
    try:
        import faulthandler
        import os
        import time
        import FreeCAD
        folder = os.path.join(FreeCAD.getUserAppDataDir(), "CadRibbon")
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "awaria.log")
        if os.path.exists(path) and os.path.getsize(path) > 512 * 1024:
            os.replace(path, path + ".old")
        log = open(path, "a", encoding="utf-8")
        log.write("\n=== start FreeCAD %s ===\n" % time.strftime("%Y-%m-%d %H:%M:%S"))
        log.flush()
        faulthandler.enable(file=log, all_threads=True)
        return log
    except Exception:
        return None


_cadribbon_crash_file = _cadribbon_crash_log()  # plik musi zostać otwarty


def _cadribbon_start():
    try:
        from . import cadribbon_ui
        cadribbon_ui.repair_toolbar_params()  # przed pierwszym workbenchem
        cadribbon_ui.boot()
    except Exception:
        import traceback
        import FreeCAD
        FreeCAD.Console.PrintError("CadRibbon: błąd startu\n%s\n" % traceback.format_exc())


_cadribbon_start()
