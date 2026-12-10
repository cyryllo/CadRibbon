# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
# Wyszukiwarka komend (przycisk na wstążce) i skróty jednoklawiszowe: prawdziwe naciśnięcia klawiszy (QTest –
# z obsługą skrótów Qt). Dodatek przechwytuje tylko klawisze, których FreeCAD nie używa: w szkicu R, D, O, X,
# w Part Design E, H, F, M, I. S, L, C, E w szkicu zostają przy FreeCAD. Pola tekstowe i wyłączenie opcji.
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


def key(k):
    K._router.last = None
    QtTest.QTest.keyClick(viewport(), k)
    QtWidgets.QApplication.processEvents()
    return K._router.last


@step(500)
def s_not_ours():
    App.newDocument("T")
    check(key(Qt.Key_S) is None and not popup_visible(), "S nie jest przechwytywane (sekwencje FreeCAD S, B / S, F)")
    check(set(K.SKETCH_KEYS) == set("RDOXU") and set(K.MODEL_KEYS) == set("EHFMIU") and set(K.OTHER_KEYS) == {"U"},
          "tylko klawisze bez kolizji z FreeCAD: szkic %s, Part Design %s" % (sorted(K.SKETCH_KEYS), sorted(K.MODEL_KEYS)))
    check(ribbon().search_btn.isVisible() and "U" in ribbon().search_btn.text(), "przycisk „Szukaj komendy  U” na wstążce")
    check(key(Qt.Key_U) == K.SEARCH, "U otwiera wyszukiwarkę")


@step(800)
def search_results():
    check(popup_visible(), "wyszukiwarka otwarta klawiszem U")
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
    QtTest.QTest.keyClick(edit, Qt.Key_E)
    check(edit.text().lower() == "e" and K._router.last is None, "w polu tekstowym E to zwykła litera")
    state["edit"] = edit
    edit.hide()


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
    check(R.command_state("Sketcher_CreateRectangle")[1] == "R", "podpowiedź w szkicu pokazuje skrót R")
    hint = R.command_state("Sketcher_CreateLine")[1]
    check(hint != "L", "linia: podpowiedź ze skrótem FreeCAD, nie L (%r)" % hint)
    keys_now = K.current_keys()
    check(K.in_sketch_edit() and not any(k in keys_now for k in "LCTPES"),
          "w szkicu dodatek nie ma klawiszy L, C, T, P, E, S (należą do FreeCAD): %s" % sorted(keys_now))
    check(key(Qt.Key_R) == "Sketcher_CreateRectangle", "R w szkicu = prostokąt")
    QtTest.QTest.keyClick(viewport(), Qt.Key_Escape)
    for k, name in ((Qt.Key_L, "L"), (Qt.Key_C, "C")):  # prawdziwe naciśnięcie: obsługuje FreeCAD
        check(K.in_sketch_edit() and key(k) is None, "%s w szkicu zostaje przy FreeCAD (dodatek nie przechwytuje)" % name)
        QtTest.QTest.keyClick(viewport(), Qt.Key_Escape)
    check(not popup_visible(), "S w szkicu nie otwiera wyszukiwarki")
    check(key(Qt.Key_U) == K.SEARCH and popup_visible(), "U w szkicu otwiera wyszukiwarkę")
    SR._popup.close()


@step(800)
def leave_sketch():
    Gui.ActiveDocument.resetEdit()
    App.ActiveDocument.recompute()


@step(1000)
def model_keys():
    check(R.command_state("PartDesign_Pad")[1] == "E", "podpowiedź poza szkicem: Wyciągnięcie = E")
    Gui.Selection.clearSelection()
    Gui.Selection.addSelection(state["sketch"])
    check(key(Qt.Key_E) == "PartDesign_Pad", "E poza szkicem = wyciągnięcie")


@step(1500)
def extruded():
    pads = objects("PartDesign::Pad")
    check(len(pads) == 1 and pads[0].Profile[0] == state["sketch"], "E wyciągnęło zaznaczony szkic")
    shot("extrude")
    Gui.Control.closeDialog()
    App.ActiveDocument.recompute()


@step(800)
def measure_and_off():
    check(key(Qt.Key_I) == "Std_Measure", "I = pomiar")
    Gui.Control.closeDialog()
    R.params().SetBool("FusionKeys", False)
    check(key(Qt.Key_E) is None, "po wyłączeniu skrótów E nic nie przechwytuje")
    R.params().SetBool("FusionKeys", True)


run()
