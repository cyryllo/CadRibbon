# Okrągłe menu pod prawym przyciskiem: prawy klik -> menu (nie menu FreeCAD), „Powtórz”, przeciąganie
# prawym przyciskiem bez menu, „Menu FreeCAD…”, brak menu w szkicu i po wyłączeniu opcji.
import os, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import App, Gui, QtCore, QtWidgets, check, objects, real_click, real_drag, ribbon, run, shot, step  # noqa: E402
from PySide6 import QtTest  # noqa: E402
import cadribbon_radial as RM  # noqa: E402
import cadribbon_ui as R  # noqa: E402

Qt = QtCore.Qt
st = {}


def vp():
    return Gui.ActiveDocument.ActiveView.graphicsView().viewport()


def center():
    v = vp()
    return QtCore.QPoint(v.width() // 2, v.height() // 2 + 60)


def right_click(pos=None):
    v = vp()
    pos = pos or center()
    QtTest.QTest.mousePress(v, Qt.RightButton, Qt.NoModifier, pos)
    QtTest.QTest.mouseRelease(v, Qt.RightButton, Qt.NoModifier, pos)
    QtWidgets.QApplication.processEvents()


def close_popup_later(state):
    """Menu FreeCAD blokuje (exec) do zamknięcia – zamykamy je chwilę później i notujemy, że było."""
    def close():
        popup = QtWidgets.QApplication.activePopupWidget()
        state["freecad_menu"] = isinstance(popup, QtWidgets.QMenu) and popup is not RM._menu
        if popup is not None:
            popup.close()
    QtCore.QTimer.singleShot(400, close)


def radial_visible():
    return RM._menu is not None and RM._menu.isVisible()


def press_task(button):
    for tv in ribbon().task_views():
        for box in tv.findChildren(QtWidgets.QDialogButtonBox):
            b = box.button(button)
            if b is not None and b.isVisible():
                b.click()
                return True
    return False


def button(command):
    for b, _icon, _label, cmd in RM._menu.buttons:
        if cmd == command:
            return b
    return None


@step(500)
def make_box():
    R.run_command("PartDesign_CompPrimitiveAdditive#0")


@step(1200)
def accept_box():
    check(press_task(QtWidgets.QDialogButtonBox.Ok), "prostopadłościan zatwierdzony")


@step(800)
def real_right_click():
    # prawdziwy klik przez serwer X: Qt dorabia zdarzenie „menu kontekstowe” (jak u użytkownika)
    st["real"] = real_click(vp(), center(), 3)


@step(1200)
def real_right_click_result():
    if st["real"]:
        popup = QtWidgets.QApplication.activePopupWidget()
        check(radial_visible() and popup is RM._menu,
              "prawdziwy prawy klik otwiera okrągłe menu, a nie menu FreeCAD (aktywne: %s)" % (popup,))
        if popup is not None:
            popup.close()
        st["real_drag"] = real_drag(vp(), center(), 60, 30, 3)


@step(1200)
def real_drag_result():
    if st.get("real_drag"):
        check(not radial_visible(), "prawdziwe przeciąganie prawym przyciskiem nie otwiera okrągłego menu")
        popup = QtWidgets.QApplication.activePopupWidget()
        if popup is not None:
            popup.close()


@step(400)
def open_radial():
    right_click()


@step(500)
def radial_shown():
    check(radial_visible(), "prawy klik otwiera okrągłe menu")
    popup = QtWidgets.QApplication.activePopupWidget()
    check(popup is RM._menu, "nie otworzyło się menu FreeCAD (aktywne: %s)" % (popup,))
    repeat = button(RM.REPEAT)
    rects = [b.geometry() for b, *_ in RM._menu.buttons]
    overlaps = [(i, j) for i in range(len(rects)) for j in range(i + 1, len(rects)) if rects[i].intersects(rects[j])]
    check(not overlaps, "przyciski okrągłego menu nie nachodzą na siebie: %s" % overlaps)
    check(repeat is not None and "Prostopad" in repeat.text() and repeat.isEnabled(),
          "„Powtórz” wskazuje ostatnią komendę: %s" % (repeat.text() if repeat else None))
    shot("radial")
    repeat.click()


@step(1200)
def repeated():
    check(len(objects("PartDesign::AdditiveBox")) == 2, "„Powtórz” utworzył drugi prostopadłościan")
    press_task(QtWidgets.QDialogButtonBox.Ok)


@step(800)
def right_drag():
    v = vp()
    p = center()
    QtTest.QTest.mousePress(v, Qt.RightButton, Qt.NoModifier, p)
    for dx in (5, 12, 25, 40):
        QtTest.QTest.mouseMove(v, p + QtCore.QPoint(dx, dx // 2))
    QtTest.QTest.mouseRelease(v, Qt.RightButton, Qt.NoModifier, p + QtCore.QPoint(40, 20))
    QtWidgets.QApplication.processEvents()
    check(not radial_visible(), "przeciąganie prawym przyciskiem nie otwiera okrągłego menu")
    popup = QtWidgets.QApplication.activePopupWidget()
    if popup is not None:
        popup.close()
    right_click()


@step(500)
def freecad_menu():
    check(radial_visible(), "okrągłe menu ponownie")
    st["menu"] = {}
    close_popup_later(st["menu"])
    button(RM.FREECAD_MENU).click()


@step(1200)
def freecad_menu_shown():
    check(st["menu"].get("freecad_menu"), "„Menu FreeCAD…” otwiera zwykłe menu FreeCAD")
    body = Gui.ActiveDocument.ActiveView.getActiveObject("pdbody")
    sk = body.newObject("Sketcher::SketchObject", "Szkic")
    sk.AttachmentSupport = [(body.Origin.OriginFeatures[3], "")]
    sk.MapMode = "FlatFace"
    App.ActiveDocument.recompute()
    Gui.ActiveDocument.setEdit(sk.Name)


@step(1500)
def in_sketch():
    state = {}
    close_popup_later(state)
    right_click()
    check(not radial_visible(), "w szkicu prawy przycisk działa jak w FreeCAD")
    Gui.ActiveDocument.resetEdit()


@step(1000)
def other_workbench():
    Gui.activateWorkbench("AssemblyWorkbench")  # FreeCAD potrafi przełączyć workbench „po cichu”
    right_click()
    check(radial_visible(), "okrągłe menu działa też po przełączeniu na Złożenie")
    if RM._menu is not None:
        RM._menu.close()
    Gui.activateWorkbench("PartDesignWorkbench")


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
