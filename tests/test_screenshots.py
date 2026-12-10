# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
# Zrzuty ekranu do dokumentacji (nie jest częścią zwykłych testów):
#   tests/run_tests.sh screenshots screenshots_en
#   python3 tests/copy_screenshots.py <katalog wyników>   # -> docs/screenshots/{pl,en}
# Buduje przykładowy model i pokazuje: wstążkę, okrągłe menu (ściana, szkic), oś czasu, okno zadań,
# ostrzeżenie o uszkodzonym kształcie, wybór płaszczyzny szkicu, edytor układu, zakładkę FEM.
import os, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import App, Gui, QtCore, QtWidgets, check, ribbon, run, screen_point, shot, step  # noqa: E402
from PySide6 import QtTest  # noqa: E402
import Part  # noqa: E402
from freecad.CadRibbon import cadribbon_radial as RM  # noqa: E402
from freecad.CadRibbon import cadribbon_timeline as TL  # noqa: E402
from freecad.CadRibbon import cadribbon_ui as R  # noqa: E402
from freecad.CadRibbon.cadribbon_i18n import english  # noqa: E402

Qt = QtCore.Qt
st = {}
DOC = "Enclosure" if english() else "Obudowa"
DOC2 = "Sketch" if english() else "Szkic"


def vp():
    return Gui.ActiveDocument.ActiveView.graphicsView().viewport()


def right_click(pos):
    QtTest.QTest.mousePress(vp(), Qt.RightButton, Qt.NoModifier, pos)
    QtTest.QTest.mouseRelease(vp(), Qt.RightButton, Qt.NoModifier, pos)
    QtWidgets.QApplication.processEvents()


def press_task(which):
    for tv in ribbon().task_views():
        for box in tv.findChildren(QtWidgets.QDialogButtonBox):
            b = box.button(which)
            if b is not None and b.isVisible():
                b.click()
                return True
    return False


def sketch(body, name, z, geometry):
    sk = body.newObject("Sketcher::SketchObject", name)
    sk.AttachmentSupport = [(body.Origin.OriginFeatures[3], "")]
    sk.MapMode = "FlatFace"
    sk.AttachmentOffset = App.Placement(App.Vector(0, 0, z), App.Rotation())
    for g in geometry:
        sk.addGeometry(g)
    return sk


def rect(x0, y0, x1, y1):
    p = [App.Vector(x0, y0, 0), App.Vector(x1, y0, 0), App.Vector(x1, y1, 0), App.Vector(x0, y1, 0)]
    return [Part.LineSegment(p[i], p[(i + 1) % 4]) for i in range(4)]


def view_iso():
    v = Gui.ActiveDocument.ActiveView
    v.viewIsometric()
    v.fitAll()
    QtWidgets.QApplication.processEvents()


@step(800)
def build():
    App.newDocument(DOC)
    R.run_command("CadRibbon_NewComponent")
    body = Gui.ActiveDocument.ActiveView.getActiveObject("pdbody")
    doc = App.ActiveDocument
    base = sketch(body, "Sketch", 0, rect(-30, -20, 30, 20))
    pad = body.newObject("PartDesign::Pad", "Pad")
    pad.Profile = base
    pad.Length = 20
    doc.recompute()
    hole = sketch(body, "Sketch001", 20, [Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 9)])
    pocket = body.newObject("PartDesign::Pocket", "Pocket")
    pocket.Profile = hole
    pocket.Length = 12
    doc.recompute()
    edges = ["Edge%d" % (i + 1) for i, e in enumerate(pocket.Shape.Edges)
             if e.Curve.TypeId == "Part::GeomLine" and abs(e.Length - 20) < 1e-6]
    fillet = body.newObject("PartDesign::Fillet", "Fillet")
    fillet.Base = (pocket, edges)
    fillet.Radius = 4
    doc.recompute()
    for o in (base, hole):
        o.ViewObject.Visibility = False
    st["body"], st["pad"], st["pocket"], st["fillet"] = body, pad, pocket, fillet
    Gui.Selection.clearSelection()
    view_iso()


@step(1000)
def overview():
    check(len(st["body"].Group) >= 5, "model zbudowany")
    shot("ribbon")
    # okrągłe menu na górnej ścianie (obok otworu)
    right_click(screen_point(App.Vector(20, 10, 20)).toPoint())


@step(700)
def radial_face():
    check(RM._menu is not None and RM._menu.isVisible(), "okrągłe menu na ścianie")
    shot("radial_face")
    RM._menu.close()
    Gui.Selection.clearSelection()
    # drugi komponent z walcem obok obudowy: oś czasu pokazuje cały projekt (każda bryła w swoim kolorze)
    R.run_command("CadRibbon_NewComponent")
    body2 = Gui.ActiveDocument.ActiveView.getActiveObject("pdbody")
    sk = sketch(body2, "Sketch003", 0, [Part.Circle(App.Vector(50, 0, 0), App.Vector(0, 0, 1), 9)])
    boss = body2.newObject("PartDesign::Pad", "Pad001")
    boss.Profile = sk
    boss.Length = 28
    App.ActiveDocument.recompute()
    sk.ViewObject.Visibility = False
    st["body2"] = body2
    view_iso()


@step(900)
def timeline_roll_back():
    TL._timeline.move_to_boundary(TL._timeline.strip.items.index(st["pocket"]) + 1)  # przed Fillet i drugą bryłą


@step(1000)
def timeline_rolled_back():
    check(st["body"].Tip == st["pocket"] and st["body2"].Tip is None, "oś czasu cofnięta w obu bryłach")
    check(len(TL._timeline.strip.body_colors) == 2, "dwie bryły na osi czasu")
    shot("timeline")
    TL._timeline.step("end")
    view = Gui.ActiveDocument.ActiveView  # dalsze sceny na pierwszej bryle: ona ma być aktywna
    view.setActiveObject("part", st["body"].getParentGeoFeatureGroup())
    view.setActiveObject("pdbody", st["body"])
    Gui.ActiveDocument.setEdit(st["pad"].Name)


@step(1500)
def task_panel():
    check(bool(Gui.Control.activeDialog()), "okno zadań wyciągnięcia")
    shot("task_panel")
    press_task(QtWidgets.QDialogButtonBox.Cancel)


@step(1000)
def shell():
    fillet = st["fillet"]
    top = [i for i, f in enumerate(fillet.Shape.Faces)
           if abs(f.CenterOfMass.z - 20) < 1e-6 and f.Surface.TypeId == "Part::GeomPlane"]
    Gui.Selection.clearSelection()
    if top:
        Gui.Selection.addSelection(fillet, "Face%d" % (top[0] + 1))
    Gui.runCommand("PartDesign_Thickness", 0)


@step(2500)
def shell_warning():
    shot("shell_warning")
    press_task(QtWidgets.QDialogButtonBox.Cancel)


@step(1200)
def sketch_edit():
    Gui.Selection.clearSelection()
    doc = App.ActiveDocument
    sk = sketch(st["body"], "Sketch002", 0, rect(-20, -12, 20, 12) + [Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 6)])
    sk.AttachmentOffset = App.Placement(App.Vector(0, 0, 0), App.Rotation())
    doc.recompute()
    st["sketch"] = sk
    Gui.ActiveDocument.setEdit(sk.Name)


@step(1800)
def sketch_radial():
    v = vp()
    right_click(QtCore.QPoint(v.width() // 3, v.height() // 2))


@step(900)
def sketch_shot():
    shot("sketch")
    if RM._menu is not None:
        RM._menu.close()
    Gui.ActiveDocument.resetEdit()
    App.ActiveDocument.removeObject(st["sketch"].Name)
    App.ActiveDocument.recompute()


@step(1000)
def plane_picker():
    App.newDocument(DOC2)
    R.run_command("CadRibbon_NewSketch")


@step(1500)
def plane_picker_shot():
    shot("new_sketch")
    QtTest.QTest.keyClick(Gui.getMainWindow(), Qt.Key_Escape)
    App.closeDocument(App.ActiveDocument.Name)
    App.setActiveDocument(DOC)
    Gui.ActiveDocument = Gui.getDocument(DOC)
    view_iso()
    ribbon().open_about(3)


@step(1200)
def layout_editor():
    shot("layout_editor")
    from freecad.CadRibbon import cadribbon_about as A
    A._dialog.close()
    Gui.activateWorkbench("FemWorkbench")


@step(2500)
def fem_tab():
    shot("fem_tab")
    Gui.activateWorkbench("PartDesignWorkbench")
    check(True, "zrzuty gotowe")


run(timeout_s=110)
