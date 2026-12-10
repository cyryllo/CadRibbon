# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
# Oś czasu: pasek na dole, historia bryły po kolei, znacznik za Tip; przeciąganie znacznika i przyciski
# cofają / przywracają historię; operacja dodana przy cofniętym znaczniku trafia w środek; dwuklik = edycja;
# menu (wyłącz operację); oznaczenie błędu; wyłączenie opcji; pasek nie jest chowany jak klasyczne paski.
import os, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import App, Gui, QtCore, QtWidgets, check, ribbon, run, shot, step  # noqa: E402
from PySide6 import QtTest  # noqa: E402
import Part  # noqa: E402
from freecad.CadRibbon import cadribbon_timeline as TL  # noqa: E402
from freecad.CadRibbon import cadribbon_ui as R  # noqa: E402

Qt = QtCore.Qt
st = {}


def tl():
    return TL._timeline


def strip():
    return tl().strip


def names():
    return [o.Name for o in strip().items]


def body():
    return App.ActiveDocument.getObject("Body")


def tip():
    return body().Tip.Name if body().Tip else None


def press_task(which):
    for tv in ribbon().task_views():
        for box in tv.findChildren(QtWidgets.QDialogButtonBox):
            b = box.button(which)
            if b is not None and b.isVisible():
                b.click()
                return True
    return False


def drag_marker(to_boundary):
    s = strip()
    y = s.height() // 2
    start = QtCore.QPoint(int(s.boundary_x(s.marker_boundary())), y)
    end = QtCore.QPoint(int(s.boundary_x(to_boundary)), y)
    QtTest.QTest.mousePress(s, Qt.LeftButton, Qt.NoModifier, start)
    QtTest.QTest.mouseMove(s, QtCore.QPoint((start.x() + end.x()) // 2, y))
    QtTest.QTest.mouseMove(s, end)
    QtTest.QTest.mouseRelease(s, Qt.LeftButton, Qt.NoModifier, end)


def item_point(i):
    s = strip()
    return QtCore.QPoint(int(s.boundary_x(i) + TL.CELL / 2), s.height() // 2)


@step(500)
def build():
    doc = App.newDocument("Historia")
    b = doc.addObject("PartDesign::Body", "Body")
    Gui.ActiveDocument.ActiveView.setActiveObject("pdbody", b)
    sk = b.newObject("Sketcher::SketchObject", "Sketch")
    sk.AttachmentSupport = [(b.Origin.OriginFeatures[3], "")]
    sk.MapMode = "FlatFace"
    sk.addGeometry(Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 10))
    pad = b.newObject("PartDesign::Pad", "Pad")
    pad.Profile = sk
    pad.Length = 10
    doc.recompute()
    st["edge"] = "Edge%d" % (1 + [i for i, e in enumerate(pad.Shape.Edges) if abs(e.CenterOfMass.z - 10) < 1e-6][0])
    fillet = b.newObject("PartDesign::Fillet", "Fillet")
    fillet.Base = (pad, [st["edge"]])
    fillet.Radius = 2
    doc.recompute()
    Gui.ActiveDocument.ActiveView.viewIsometric()
    Gui.ActiveDocument.ActiveView.fitAll()


@step(900)
def shown():
    mw = Gui.getMainWindow()
    check(tl() is not None and tl().toolbar.isVisible(), "oś czasu widoczna")
    check(mw.toolBarArea(tl().toolbar) == Qt.BottomToolBarArea, "oś czasu na dole okna")
    check(names() == ["Sketch", "Pad", "Fillet"], "historia bryły po kolei: %s" % names())
    check(strip().marker_boundary() == 3, "znacznik za ostatnią operacją (%d)" % strip().marker_boundary())
    check("Historia" in tl().label.text(), "nazwa projektu (dokumentu) przy osi: %s" % tl().label.text())
    shot("timeline")
    drag_marker(2)  # za Pad


@step(900)
def dragged():
    check(tip() == "Pad", "przeciągnięcie znacznika cofnęło historię do Pad (Tip=%s)" % tip())
    check(not App.ActiveDocument.Fillet.ViewObject.Visibility and App.ActiveDocument.Pad.ViewObject.Visibility,
          "widać Pad, Fillet schowany")
    check(strip().marker_boundary() == 2, "znacznik za Pad")
    shot("rolled_back")
    # operacja dodana teraz trafia za Pad, przed Fillet
    ch = body().newObject("PartDesign::Chamfer", "Chamfer")
    ch.Base = (App.ActiveDocument.Pad, [st["edge"]])
    ch.Size = 1
    App.ActiveDocument.recompute()


@step(900)
def inserted():
    check(names() == ["Sketch", "Pad", "Chamfer", "Fillet"], "nowa operacja w środku historii: %s" % names())
    check(tip() == "Chamfer" and strip().marker_boundary() == 3, "znacznik za nową operacją (Tip=%s)" % tip())
    tl().buttons["end"].click()


@step(900)
def to_end():
    check(tip() == "Fillet", "⏭ – koniec historii (Tip=%s)" % tip())
    check(App.ActiveDocument.Fillet.BaseFeature.Name == "Chamfer", "Fillet liczony teraz po Chamfer")
    tl().buttons["prev"].click()


@step(700)
def prev():
    check(tip() == "Chamfer", "◀ – krok wstecz (Tip=%s)" % tip())
    tl().buttons["start"].click()


@step(700)
def start():
    check(tip() is None and strip().marker_boundary() == 0, "⏮ – początek historii (Tip=%s)" % tip())
    tl().buttons["next"].click()


@step(700)
def next_():
    check(tip() == "Pad", "▶ – krok naprzód od początku: Pad (Tip=%s)" % tip())
    tl().buttons["end"].click()
    App.ActiveDocument.undo()  # cofnięcie (Ctrl+Z) przywraca poprzedni koniec


@step(700)
def undo():
    check(tip() == "Pad", "przesunięcie znacznika da się cofnąć (Tip=%s)" % tip())
    tl().buttons["end"].click()
    QtTest.QTest.mouseClick(strip(), Qt.LeftButton, Qt.NoModifier, item_point(1))


@step(600)
def selected():
    sel = [o.Name for o in Gui.Selection.getSelection()]
    check(sel == ["Pad"], "klik zaznacza operację: %s" % sel)
    check(strip().selected == {1}, "zaznaczenie widać na osi")
    QtTest.QTest.mouseDClick(strip(), Qt.LeftButton, Qt.NoModifier, item_point(1))


@step(1500)
def edited():
    check(bool(Gui.Control.activeDialog()), "dwuklik otwiera edycję operacji")
    tl().move_to_boundary(1)
    check(tip() == "Fillet", "podczas operacji znacznik się nie rusza")
    press_task(QtWidgets.QDialogButtonBox.Cancel)


@step(1200)
def menu():
    check(not Gui.Control.activeDialog(), "edycja zamknięta")
    chamfer = App.ActiveDocument.Chamfer
    m = tl().context_menu(chamfer, QtCore.QPoint(0, 0), run=False)
    texts = [a.text() for a in m.actions() if a.text()]
    check(texts == ["Edytuj", "Przesuń znacznik za tę operację", "Wyłącz operację", "Zmień nazwę…", "Usuń"],
          "menu pozycji: %s" % texts)
    next(a for a in m.actions() if a.text() == "Wyłącz operację").trigger()


@step(800)
def suppressed():
    check(App.ActiveDocument.Chamfer.Suppressed, "„Wyłącz operację” wyłączyła Chamfer")
    tl().toggle_suppress(App.ActiveDocument.Chamfer)
    # uszkodzona operacja: zaokrąglenie większe niż bryła
    App.ActiveDocument.Fillet.Radius = 30
    App.ActiveDocument.recompute()


@step(900)
def problem():
    check(not App.ActiveDocument.Chamfer.Suppressed, "ponowne włączenie")
    i = names().index("Fillet")
    check(bool(strip().problems.get(i)), "operacja z błędem oznaczona na osi (%s)" % strip().problems.get(i))
    shot("problem")
    App.ActiveDocument.Fillet.Radius = 2
    App.ActiveDocument.recompute()
    ribbon().apply_toolbars()  # chowanie klasycznych pasków nie może schować osi czasu


@step(600)
def not_hidden():
    check(tl().toolbar.isVisible(), "oś czasu zostaje po schowaniu klasycznych pasków")
    ribbon().set_option("timeline", False)
    check(not tl().toolbar.isVisible(), "opcja wyłącza oś czasu")
    ribbon().set_option("timeline", True)
    check(tl().toolbar.isVisible(), "opcja włącza oś czasu")
    # drugi komponent z bryłą: oś czasu obejmuje cały projekt
    R.run_command("CadRibbon_NewComponent")
    b2 = Gui.ActiveDocument.ActiveView.getActiveObject("pdbody")
    sk = b2.newObject("Sketcher::SketchObject", "Sketch2")
    sk.AttachmentSupport = [(b2.Origin.OriginFeatures[3], "")]
    sk.MapMode = "FlatFace"
    sk.addGeometry(Part.Circle(App.Vector(30, 0, 0), App.Vector(0, 0, 1), 5))
    pad2 = b2.newObject("PartDesign::Pad", "Pad2")
    pad2.Profile = sk
    pad2.Length = 5
    App.ActiveDocument.recompute()
    st["b2"] = b2


@step(900)
def project():
    b2 = st["b2"]
    check(names() == ["Sketch", "Pad", "Chamfer", "Fillet", "Sketch2", "Pad2"], "cała historia projektu: %s" % names())
    check(len(strip().body_colors) == 2, "dwie bryły oznaczone kolorami")
    check(strip().marker_boundary() == 6, "znacznik na końcu projektu")
    drag_marker(2)  # za Pad pierwszej bryły


@step(900)
def project_rolled_back():
    b2 = st["b2"]
    check(tip() == "Pad" and b2.Tip is None, "znacznik ustawia koniec historii obu brył (Tip=%s, %s)"
          % (tip(), b2.Tip.Name if b2.Tip else None))
    check(strip().rolled == {2, 3, 4, 5}, "za znacznikiem wyszarzone operacje obu brył: %s" % sorted(strip().rolled))
    shot("project_rolled_back")
    ch = body().newObject("PartDesign::Chamfer", "Chamfer2")  # wstawiona w środek historii pierwszej bryły
    ch.Base = (App.ActiveDocument.Pad, [st["edge"]])
    ch.Size = 0.5
    App.ActiveDocument.recompute()


@step(900)
def project_inserted():
    check(names().index("Chamfer2") == 2, "wstawiona operacja na swoim miejscu osi, nie na końcu: %s" % names())
    check(tip() == "Chamfer2" and strip().marker_boundary() == 3, "znacznik za wstawioną operacją")
    tl().buttons["end"].click()


@step(900)
def project_end():
    b2 = st["b2"]
    check(tip() == "Fillet" and b2.Tip is not None and b2.Tip.Name == "Pad2", "⏭ przywraca koniec obu brył")
    check(not strip().rolled, "nic nie jest wyszarzone")
    shot("project")


run()
