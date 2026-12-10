# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
# Wyszukiwarka komend (S) i skróty Fusion: prawdziwe naciśnięcia klawiszy (QTest – z obsługą
# skrótów Qt), także kolizje ze skrótami FreeCAD w szkicu (L, C, E) i pola tekstowe.
import os, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import App, Gui, QtCore, QtWidgets, check, objects, ribbon, run, shot, step  # noqa: E402
from PySide6 import QtTest  # noqa: E402  (nakładka PySide w FreeCAD nie ma QtTest)
import Part  # noqa: E402
from freecad.CadRibbon import cadribbon_keys as K  # noqa: E402
from freecad.CadRibbon import cadribbon_search as SR  # noqa: E402
from freecad.CadRibbon import cadribbon_ui as R  # noqa: E402

Qt = QtCore.Qt
state = {}


def viewport():
    vp = Gui.ActiveDocument.ActiveView.graphicsView().viewport()
    vp.setFocus()
    QtWidgets.QApplication.processEvents()
    return vp


def popup_visible():
    return SR._popup is not None and SR._popup.isVisible()


def results():
    lst = SR._popup.list
    return [lst.topLevelItem(i).text(0) for i in range(lst.topLevelItemCount())]


def search(text):
    SR._popup.edit.clear()
    QtTest.QTest.keyClicks(SR._popup.edit, text)
    return results()


@step(500)
def press_s():
    check(ribbon().search_btn.isVisible(), "przycisk „Szukaj komendy” na wstążce")
    App.newDocument("T")
    QtTest.QTest.keyClick(viewport(), Qt.Key_S)


@step(800)
def search_results():
    check(popup_visible(), "S otwiera wyszukiwarkę")
    check(K._router.last == K.SEARCH, "S obsłużone przez skróty Fusion (nie przez FreeCAD)")
    shot("search_empty")
    r = search("walec")
    check(r and r[0] == "Walec", "„walec” → Walec na pierwszym miejscu: %s" % r[:3])
    shot("search_walec")
    r = search("wyciagniecie")
    check(r and r[0] == "Wyciągnięcie", "bez polskich znaków: „wyciagniecie” → %s" % r[:3])
    r = search("pad")
    check("Wyciągnięcie" in r[:3], "po angielsku: „pad” → Wyciągnięcie w czołówce: %s" % r[:3])
    r = search("walec")
    QtTest.QTest.keyClick(SR._popup.edit, Qt.Key_Return)


@step(1000)
def walec_created():
    check(not popup_visible(), "Enter zamyka wyszukiwarkę")
    check(any(o.isDerivedFrom("PartDesign::AdditiveCylinder") for o in App.ActiveDocument.Objects),
          "Enter uruchomił Walec (komponent założony automatycznie)")
    check(SR.recent()[:1] == ["PartDesign_CompPrimitiveAdditive#1"], "Walec trafił do ostatnio używanych")
    Gui.Control.closeDialog()
    # pole tekstowe w oknie głównym: litery nie są skrótami
    edit = QtWidgets.QLineEdit(Gui.getMainWindow().statusBar())
    Gui.getMainWindow().statusBar().addWidget(edit)
    edit.show()
    edit.setFocus()
    QtWidgets.QApplication.processEvents()
    K._router.last = None
    QtTest.QTest.keyClick(edit, Qt.Key_S)
    check(edit.text().lower() == "s" and K._router.last is None and not popup_visible(),
          "w polu tekstowym S to zwykła litera")
    edit.deleteLater()


@step(500)
def into_sketch():
    doc = App.ActiveDocument
    body = Gui.ActiveDocument.ActiveView.getActiveObject("pdbody")
    sk = body.newObject("Sketcher::SketchObject", "Profil")
    sk.AttachmentSupport = [(body.Origin.OriginFeatures[3], "")]
    sk.MapMode = "FlatFace"
    pts = [App.Vector(30, 0, 0), App.Vector(60, 0, 0), App.Vector(60, 20, 0), App.Vector(30, 20, 0)]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        sk.addGeometry(Part.LineSegment(a, b))
    doc.recompute()
    state["sketch"] = sk
    Gui.ActiveDocument.setEdit(sk.Name)


@step(1500)
def sketch_keys():
    sk = state["sketch"]
    check(R.command_state("Sketcher_CreateLine")[1] == "L", "podpowiedź w szkicu pokazuje skrót L")
    constraints = len(sk.Constraints)
    K._router.last = None
    QtTest.QTest.keyClick(viewport(), Qt.Key_L)
    QtWidgets.QApplication.processEvents()
    check(K._router.last == "Sketcher_CreateLine", "L w szkicu = linia (było: wymiar poziomy)")
    QtTest.QTest.keyClick(viewport(), Qt.Key_Escape)
    QtTest.QTest.keyClick(viewport(), Qt.Key_C)
    QtWidgets.QApplication.processEvents()
    check(K._router.last == "Sketcher_CreateCircle", "C w szkicu = okrąg (było: zbieżność)")
    QtTest.QTest.keyClick(viewport(), Qt.Key_Escape)
    check(len(sk.Constraints) == constraints, "żadne wiązanie FreeCAD nie zostało uruchomione")


@step(800)
def finish_and_extrude():
    QtTest.QTest.keyClick(viewport(), Qt.Key_E)


@step(1500)
def extruded():
    check(Gui.ActiveDocument.getInEdit() is None or not Gui.ActiveDocument.getInEdit().Object.isDerivedFrom(
        "Sketcher::SketchObject"), "E zamknęło szkic")
    pads = objects("PartDesign::Pad")
    check(len(pads) == 1 and pads[0].Profile[0] == state["sketch"], "E wyciągnęło szkic")
    shot("extrude")
    Gui.Control.closeDialog()
    App.ActiveDocument.recompute()


@step(800)
def model_keys():
    check(R.command_state("PartDesign_Pad")[1] == "E", "podpowiedź poza szkicem: Wyciągnięcie = E")
    K._router.last = None
    QtTest.QTest.keyClick(viewport(), Qt.Key_I)
    QtWidgets.QApplication.processEvents()
    check(K._router.last == "Std_Measure", "I = pomiar")
    Gui.Control.closeDialog()
    R.params().SetBool("FusionKeys", False)
    K._router.last = None
    QtTest.QTest.keyClick(viewport(), Qt.Key_S)
    QtWidgets.QApplication.processEvents()
    check(K._router.last is None and not popup_visible(), "po wyłączeniu skrótów S nic nie przechwytuje")
    R.params().SetBool("FusionKeys", True)


run()
