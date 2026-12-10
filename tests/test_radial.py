# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
# Okrągłe menu pod prawym przyciskiem: prawdziwy klik i przeciąganie (XTest), „Powtórz”, menu zależne od
# kontekstu (ściana, krawędź, puste miejsce), lista pod okręgiem (Izoluj / Zakończ izolację, Menu FreeCAD…),
# okrągłe menu szkicu zamiast menu FreeCAD, aktywne narzędzie szkicu nadal kończone prawym klikiem,
# inny workbench, wyłączenie opcji.
import os, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import (App, Gui, QtCore, QtWidgets, check, objects, real_click, real_drag, ribbon,  # noqa: E402
                     run, screen_point, shot, step)
from PySide6 import QtTest  # noqa: E402
from freecad.CadRibbon import cadribbon_radial as RM  # noqa: E402
from freecad.CadRibbon import cadribbon_ui as R  # noqa: E402

Qt = QtCore.Qt
st = {}


def vp():
    return Gui.ActiveDocument.ActiveView.graphicsView().viewport()


def empty_spot():
    v = vp()
    return QtCore.QPoint(v.width() - 60, v.height() - 60)  # róg widoku – poza modelem


def at(vector):
    return screen_point(vector).toPoint()


def right_click(pos=None):
    v = vp()
    pos = pos or empty_spot()
    QtTest.QTest.mousePress(v, Qt.RightButton, Qt.NoModifier, pos)
    QtTest.QTest.mouseRelease(v, Qt.RightButton, Qt.NoModifier, pos)
    QtWidgets.QApplication.processEvents()


def close_popup_later(state, delay=400):
    """Menu FreeCAD blokuje (exec) do zamknięcia – zamykamy je chwilę później i notujemy, co było."""
    def close():
        popup = QtWidgets.QApplication.activePopupWidget()
        state["freecad_menu"] = isinstance(popup, QtWidgets.QMenu) and popup is not RM._menu
        state["radial"] = popup is RM._menu
        if popup is not None and popup is not RM._menu:
            popup.close()
    QtCore.QTimer.singleShot(delay, close)


def radial_visible():
    return RM._menu is not None and RM._menu.isVisible()


def close_radial():
    if radial_visible():
        RM._menu.close()


def press_task(button):
    for tv in ribbon().task_views():
        for box in tv.findChildren(QtWidgets.QDialogButtonBox):
            b = box.button(button)
            if b is not None and b.isVisible():
                b.click()
                return True
    return False


def ring_labels():
    return [label for _b, _i, label, _a in RM._menu.buttons]


def item(action):
    for b, _icon, _label, a in RM._menu.buttons:
        if a == action:
            return b
    for b, _label, a in RM._menu.list_buttons:
        if a == action:
            return b
    return None


@step(500)
def make_boxes():
    R.run_command("PartDesign_CompPrimitiveAdditive#0")


@step(1200)
def accept_box():
    check(press_task(QtWidgets.QDialogButtonBox.Ok), "prostopadłościan zatwierdzony")
    Gui.ActiveDocument.ActiveView.viewIsometric()


@step(1500)
def real_right_click():
    Gui.ActiveDocument.ActiveView.fitAll()
    QtWidgets.QApplication.processEvents()
    # prawdziwy klik przez serwer X: Qt dorabia zdarzenie „menu kontekstowe” (jak u użytkownika)
    st["real"] = real_click(vp(), empty_spot(), 3)


@step(1200)
def real_right_click_result():
    if st["real"]:
        popup = QtWidgets.QApplication.activePopupWidget()
        check(radial_visible() and popup is RM._menu,
              "prawdziwy prawy klik otwiera okrągłe menu, a nie menu FreeCAD (aktywne: %s)" % (popup,))
        close_radial()
        st["real_drag"] = real_drag(vp(), empty_spot() - QtCore.QPoint(200, 150), 60, 30, 3)


@step(1200)
def real_drag_result():
    if st.get("real_drag"):
        check(not radial_visible(), "prawdziwe przeciąganie prawym przyciskiem nie otwiera okrągłego menu")
        popup = QtWidgets.QApplication.activePopupWidget()
        if popup is not None:
            popup.close()
    right_click()


@step(500)
def empty_context():
    check(radial_visible() and RM._menu.context == "none", "puste miejsce: menu ogólne (%s)"
          % (RM._menu.context if RM._menu else None))
    rects = [b.geometry() for b, *_ in RM._menu.buttons + RM._menu.list_buttons]
    overlaps = [(i, j) for i in range(len(rects)) for j in range(i + 1, len(rects)) if rects[i].intersects(rects[j])]
    check(not overlaps, "przyciski i lista nie nachodzą na siebie: %s" % overlaps)
    labels = [label for _b, label, _a in RM._menu.list_buttons]
    check("Szukaj komendy…" in labels and "Menu FreeCAD…" in labels, "lista pod okręgiem: %s" % labels)
    repeat = RM._menu.buttons[0][0]
    check("Prostopad" in repeat.text() and repeat.isEnabled(), "„Powtórz” wskazuje ostatnią komendę: %s" % repeat.text())
    shot("radial")
    repeat.click()


@step(1200)
def repeated():
    check(len(objects("PartDesign::AdditiveBox")) == 2, "„Powtórz” utworzył drugi prostopadłościan")
    press_task(QtWidgets.QDialogButtonBox.Ok)
    Gui.Selection.clearSelection()


@step(800)
def face_context():
    right_click(at(App.Vector(3, 3, 10)))  # górna ściana prostopadłościanu 10x10x10


@step(500)
def face_menu():
    check(radial_visible() and RM._menu.context == "face", "ściana pod kursorem: menu ściany (%s)" % RM._menu.context)
    check("Szkic na ścianie" in ring_labels(), "menu ściany ma „Szkic na ścianie”: %s" % ring_labels())
    sel = Gui.Selection.getSelectionEx("", 0)
    check(sel and any("Face" in s for x in sel for s in x.SubElementNames), "ściana pod kursorem została zaznaczona")
    shot("face")
    close_radial()
    Gui.Selection.clearSelection()
    right_click(at(App.Vector(10, 5, 10)))  # krawędź górna od strony +X


@step(500)
def edge_menu():
    check(radial_visible() and RM._menu.context == "edge", "krawędź pod kursorem: menu krawędzi (%s)" % RM._menu.context)
    check(ring_labels()[1:3] == ["Zaokrąglenie", "Fazowanie"], "menu krawędzi: %s" % ring_labels())
    close_radial()
    Gui.Selection.clearSelection()
    right_click(at(App.Vector(10, 10, 10)))  # narożnik


@step(500)
def vertex_menu():
    check(radial_visible() and RM._menu.context == "vertex", "narożnik pod kursorem: menu narożnika (%s)"
          % RM._menu.context)
    check(ring_labels()[1:3] == ["Zaokrąglij narożnik", "Fazuj narożnik"], "menu narożnika: %s" % ring_labels())
    shot("vertex")
    item(RM.CORNER_FILLET).click()


@step(1500)
def corner_fillet():
    fillet = objects("PartDesign::Fillet")
    check(len(fillet) == 1, "„Zaokrąglij narożnik” otworzył zaokrąglenie")
    if fillet:
        subs = fillet[0].Base[1] if fillet[0].Base else []
        check(len(subs) == 3 and all(x.startswith("Edge") for x in subs), "zaokrąglenie narożnika: 3 krawędzie %s" % subs)
    press_task(QtWidgets.QDialogButtonBox.Ok)


@step(1200)
def plane_context():
    check(not Gui.Control.activeDialog(), "zaokrąglenie narożnika zatwierdzone")
    body = Gui.ActiveDocument.ActiveView.getActiveObject("pdbody")
    Gui.Selection.clearSelection()
    Gui.Selection.addSelection(body.Origin.OriginFeatures[3])  # płaszczyzna XY zaznaczona w drzewie
    right_click()
    check(radial_visible() and RM._menu.context == "plane", "płaszczyzna: menu płaszczyzny (%s)" % RM._menu.context)
    check(ring_labels()[1] == "Szkic na płaszczyźnie", "menu płaszczyzny: %s" % ring_labels())
    b = item(RM.EDIT)
    check(b is not None and not b.isEnabled(), "płaszczyzny bazowej nie da się edytować – „Edytuj” wyszarzone")
    close_radial()
    Gui.Selection.clearSelection()
    # izolacja: zaznaczony pierwszy komponent, drugi znika
    R.run_command("CadRibbon_NewComponent")
    R.run_command("PartDesign_CompPrimitiveAdditive#1")


@step(1200)
def isolate():
    press_task(QtWidgets.QDialogButtonBox.Ok)
    Gui.Selection.clearSelection()
    Gui.Selection.addSelection(App.ActiveDocument.getObject("Part"))
    right_click()


@step(500)
def isolate_click():
    b = item(RM.ISOLATE)
    check(b is not None and b.isEnabled(), "„Izoluj zaznaczone” dostępne przy zaznaczeniu")
    b.click()


@step(600)
def isolated():
    cyl = objects("PartDesign::AdditiveCylinder")[0]
    kinds = sorted({RM._kind(cyl, "Face%d" % (i + 1)) for i in range(len(cyl.Shape.Faces))})
    check(kinds == ["face", "face_curved"], "walec: ściany płaskie i zakrzywiona rozpoznane (%s)" % kinds)
    other = App.ActiveDocument.getObject("Part001")
    check(not other.ViewObject.Visibility, "izolacja ukryła drugi komponent")
    check(App.ActiveDocument.getObject("Part").ViewObject.Visibility, "zaznaczony komponent widoczny")
    Gui.Selection.clearSelection()
    right_click()


@step(500)
def unisolate():
    b = item(RM.UNISOLATE)
    check(b is not None and "Zakończ izolację" in b.text(), "lista proponuje „Zakończ izolację”")
    b.click()


@step(600)
def unisolated():
    check(App.ActiveDocument.getObject("Part001").ViewObject.Visibility, "„Zakończ izolację” przywróciło komponent")
    st["menu"] = {}
    right_click()
    close_popup_later(st["menu"])
    item(RM.FREECAD_MENU).click()


@step(1200)
def freecad_menu_shown():
    check(st["menu"].get("freecad_menu"), "„Menu FreeCAD…” otwiera zwykłe menu FreeCAD")
    left = [m for m in QtWidgets.QApplication.topLevelWidgets() if isinstance(m, QtWidgets.QMenu) and m.isVisible()]
    check(not left, "po zamknięciu menu FreeCAD nie otwiera się ono drugi raz: %s" % left)
    body = Gui.ActiveDocument.ActiveView.getActiveObject("pdbody")
    sk = body.newObject("Sketcher::SketchObject", "Szkic")
    sk.AttachmentSupport = [(body.Origin.OriginFeatures[3], "")]
    sk.MapMode = "FlatFace"
    App.ActiveDocument.recompute()
    Gui.ActiveDocument.setEdit(sk.Name)


@step(1500)
def sketch_no_tool():
    st["sk"] = {}
    close_popup_later(st["sk"], 500)
    right_click(empty_spot())


@step(900)
def sketch_radial():
    check(not st["sk"].get("freecad_menu") and radial_visible() and RM._menu.context == "in_sketch",
          "w szkicu (bez narzędzia) zamiast menu FreeCAD okrągłe menu szkicu (%s)"
          % (RM._menu.context if RM._menu else None))
    check("Linia" in ring_labels() and "Zakończ szkic" in ring_labels(), "menu szkicu: %s" % ring_labels())
    others = [m for m in QtWidgets.QApplication.topLevelWidgets() if isinstance(m, QtWidgets.QMenu) and m.isVisible()]
    check(not others, "żadne menu FreeCAD nie zostało otwarte za okrągłym menu: %s" % others)
    shot("sketch")
    close_radial()
    # środek dołu widoku: po prawej leży nakładka panelu zadań szkicu
    st["sk_real"] = real_click(vp(), QtCore.QPoint(vp().width() // 2, vp().height() - 90), 3)


@step(1200)
def sketch_real_click():
    if st["sk_real"]:
        others = [m for m in QtWidgets.QApplication.topLevelWidgets() if isinstance(m, QtWidgets.QMenu) and m.isVisible()]
        check(radial_visible() and RM._menu.context == "in_sketch" and not others,
              "prawdziwy prawy klik w szkicu: tylko okrągłe menu szkicu (inne menu: %s)" % others)
        st["sk_menu"] = {}
        close_popup_later(st["sk_menu"], 500)
        item(RM.FREECAD_MENU).click()


@step(1200)
def sketch_freecad_menu():
    if st["sk_real"]:
        check(st["sk_menu"].get("freecad_menu"), "„Menu FreeCAD…” w szkicu otwiera menu FreeCAD (nie jest podmieniane)")
    close_radial()
    Gui.runCommand("Sketcher_CreateLine", 0)  # aktywne narzędzie: prawy klik ma je zakończyć
    st["tool"] = {}


@step(600)
def sketch_with_tool():
    close_popup_later(st["tool"], 500)
    right_click(empty_spot())


@step(900)
def tool_ended():
    check(not radial_visible(), "z aktywnym narzędziem prawy klik nie otwiera okrągłego menu")
    check(not st["tool"].get("freecad_menu"), "prawy klik z aktywnym narzędziem tylko je kończy")
    Gui.ActiveDocument.resetEdit()


@step(1000)
def sketch_context():
    Gui.Selection.clearSelection()
    Gui.Selection.addSelection(App.ActiveDocument.getObject("Szkic"))  # zaznaczony w drzewie
    right_click()
    check(radial_visible() and RM._menu.context == "sketch", "zaznaczony szkic: menu szkicu (%s)" % RM._menu.context)
    b = item(RM.EDIT)
    check(b is not None and b.isEnabled(), "jest „Edytuj szkic”")
    b.click()


@step(1200)
def sketch_edited():
    check(RM._editing_sketch(), "„Edytuj szkic” otworzył szkic do edycji")
    Gui.ActiveDocument.resetEdit()


@step(1000)
def other_workbench():
    Gui.activateWorkbench("AssemblyWorkbench")  # FreeCAD potrafi przełączyć workbench „po cichu”
    right_click()
    check(radial_visible(), "okrągłe menu działa też po przełączeniu na Złożenie")
    close_radial()
    Gui.activateWorkbench("PartDesignWorkbench")


@step(800)
def translucent_menu():
    check(isinstance(RM.composited(), bool), "wykrywanie kompozytora działa (%s)" % RM.composited())
    RM.TRANSLUCENT = True  # w Xvfb nie ma kompozytora – wymuszamy, żeby sprawdzić wygląd
    right_click()


@step(600)
def translucent_check():
    m = RM._menu
    check(radial_visible() and m.translucent, "menu przezroczyste (z kompozytorem)")
    check(m.mask().isEmpty(), "przezroczyste menu bez maski (KWin rysował linię wzdłuż jej krawędzi)")
    check(not any(b.graphicsEffect() for b in m.ring_pool + m.list_pool), "przyciski bez QGraphicsEffect (wywracały FreeCAD)")
    st["pool"] = list(m.ring_pool)
    img = m.grab().toImage()
    img.save(os.path.join(os.environ["CADRIBBON_TEST_OUT"], "radial_translucent.png"))
    geo = m.buttons[1][0].geometry()
    outside = img.pixelColor(geo.left() - 6, geo.center().y()).alpha()
    inside = img.pixelColor(geo.center().x(), geo.top() + 4).alpha()
    corner = [img.pixelColor(geo.left() + i, geo.top() + i).alpha() for i in range(4)]
    check(outside < 160 and inside == 255, "tło przezroczyste poza przyciskiem (%d), przycisk kryjący (%d)" % (outside, inside))
    check(any(0 < a < 255 for a in corner), "róg przycisku wygładzony: %s" % corner)
    c = m.center.geometry()
    check(c.width() == c.height() == RM.RadialMenu.CENTER, "przycisk ✕ jest okrągły (%dx%d)" % (c.width(), c.height()))
    close_radial()
    right_click()
    check(RM._menu.ring_pool[:len(st["pool"])] == st["pool"], "kolejne otwarcie używa tych samych przycisków (bez deleteLater)")
    close_radial()
    RM.TRANSLUCENT = False
    right_click()
    check(radial_visible() and not RM._menu.translucent and not RM._menu.mask().isEmpty(),
          "bez kompozytora: zwykłe okno z maską")
    close_radial()
    RM.TRANSLUCENT = None


@step(1000)
def option_off():
    ribbon().set_option("radial", False)
    st["off"] = {}
    close_popup_later(st["off"])
    right_click()
    check(not radial_visible(), "po wyłączeniu opcji brak okrągłego menu")


@step(1000)
def option_off_menu():
    check(st["off"].get("freecad_menu"), "po wyłączeniu opcji prawy klik otwiera menu FreeCAD")
    ribbon().set_option("radial", True)


run()
