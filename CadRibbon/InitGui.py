# -*- coding: utf-8 -*-
# CadRibbon: FreeCAD wykonuje ten plik przy starcie interfejsu.
# Sama wstążka instaluje się, gdy okno główne jest już gotowe (cadribbon_ui.boot).


def _cadribbon_start():
    try:
        import cadribbon_ui
        cadribbon_ui.repair_toolbar_params()  # przed pierwszym workbenchem
        cadribbon_ui.boot()
    except Exception:
        import traceback
        import FreeCAD
        FreeCAD.Console.PrintError("CadRibbon: błąd startu\n%s\n" % traceback.format_exc())


_cadribbon_start()
