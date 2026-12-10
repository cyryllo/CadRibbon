# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
# Domyślny (jasny) wygląd FreeCAD – uruchamiany bez konfiguracji użytkownika:
# wstążka rozpoznaje jasny motyw i używa jasnych ikon; zrzuty do przeglądu wyglądu.
import os, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import App, Gui, QtCore, check, ribbon, run, shot, step  # noqa: E402
import Part  # noqa: E402
from freecad.CadRibbon import cadribbon_ui as R  # noqa: E402


@step(500)
def light_detected():
    check(not R.is_dark(), "jasny motyw rozpoznany")
    btn = ribbon().groups[0][0].buttons[0]
    check(not btn.icon().isNull(), "ikony wczytane")
    check("#1f6fd1" in R.stylesheet(), "akcent wstążki w wersji jasnej")
    shot("ribbon")
    g = ribbon().groups[0][0]
    QtCore.QTimer.singleShot(500, lambda: (shot("menu"), g.menu.close()))
    g.menu.popup(g.mapToGlobal(QtCore.QPoint(0, g.height())))


@step(1200)
def task_panel():
    doc = App.newDocument("T")
    body = doc.addObject("PartDesign::Body", "Body")
    sk = body.newObject("Sketcher::SketchObject", "Sketch")
    sk.AttachmentSupport = [(body.Origin.OriginFeatures[3], "")]
    sk.MapMode = "FlatFace"
    sk.addGeometry(Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 10))
    doc.recompute()
    Gui.Selection.addSelection(sk)
    Gui.runCommand("PartDesign_Pad", 0)


@step(1500)
def task_panel_styled():
    views = ribbon().task_views()
    check(views and "#f8fafc" in views[0].styleSheet(), "okno zadań w jasnej wersji stylu")
    shot("pad_dialog")
    Gui.Control.closeDialog()
    App.closeDocument("T")
    R.run_command("CadRibbon_NewSketch")


@step(1200)
def planes():
    shot("planes")


run()
