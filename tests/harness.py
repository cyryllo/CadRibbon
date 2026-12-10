# -*- coding: utf-8 -*-
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
"""Wspólna część testów CadRibbon uruchamianych wewnątrz FreeCAD (patrz run_tests.sh).

Test to skrypt z krokami (@step), które wykonują się kolejno w pętli zdarzeń Qt.
Wynik trafia do <OUT>/<NAZWA>.result.json; brak pliku = awaria albo przekroczony czas.
"""

import json
import os
import traceback

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtGui, QtWidgets

OUT = os.environ["CADRIBBON_TEST_OUT"]
NAME = os.environ["CADRIBBON_TEST_NAME"]
EXPECT_ADDON = os.environ.get("CADRIBBON_EXPECT_ADDON", "1") == "1"

_steps = []
_fails = []
_checks = [0]
_log = open(os.path.join(OUT, NAME + ".log.txt"), "w", encoding="utf-8")


def log(*args):
    _log.write(" ".join(str(a) for a in args) + "\n")
    _log.flush()


def check(condition, message):
    _checks[0] += 1
    if condition:
        log("ok  ", message)
    else:
        _fails.append(message)
        log("FAIL", message)
    return condition


def step(delay=500):
    """Dekorator: krok wykonywany `delay` ms po poprzednim."""
    def deco(fn):
        _steps.append((delay, fn))
        return fn
    return deco


def shot(name):
    QtWidgets.QApplication.processEvents()
    QtWidgets.QApplication.primaryScreen().grabWindow(0).save(os.path.join(OUT, "%s_%s.png" % (NAME, name)))


# --------------------------------------------------------------------------- #
# skróty do wstążki i widoku 3D
# --------------------------------------------------------------------------- #
def ribbon():
    try:
        from freecad.CadRibbon import cadribbon_ui
        return cadribbon_ui._ribbon
    except ImportError:
        return None


def tab_texts():
    r = ribbon()
    return [r.tabs.tabText(i) for i in range(r.tabs.count())]


def visible_native_toolbars():
    mw = Gui.getMainWindow()
    return [t.objectName() for t in mw.findChildren(QtWidgets.QToolBar)
            if mw.toolBarArea(t) != QtCore.Qt.NoToolBarArea and t.isVisible() and not t.objectName().startswith("CadRibbon")]


def viewport():
    return Gui.ActiveDocument.ActiveView.graphicsView().viewport()


def screen_point(vector):
    x, y = Gui.ActiveDocument.ActiveView.getPointOnViewport(vector)
    return QtCore.QPointF(x, viewport().height() - y)


def mouse(kind, vector, button=QtCore.Qt.LeftButton):
    pt = screen_point(vector)
    etype = {"move": QtCore.QEvent.MouseMove, "press": QtCore.QEvent.MouseButtonPress,
             "release": QtCore.QEvent.MouseButtonRelease}[kind]
    btn = QtCore.Qt.NoButton if kind == "move" else button
    held = button if kind == "press" else QtCore.Qt.NoButton
    vp = viewport()
    # prawdziwy kursor też tam – inaczej Qt potrafi wysłać własne zdarzenie z jego starą pozycją
    QtGui.QCursor.setPos(vp.mapToGlobal(pt).toPoint())
    ev = QtGui.QMouseEvent(etype, pt, vp.mapToGlobal(pt), btn, held, QtCore.Qt.NoModifier)
    QtWidgets.QApplication.sendEvent(vp, ev)


def click_3d(vector):
    """Jak prawdziwa mysz: kilka ruchów do celu, potem klik."""
    for t in (0.9, 0.95, 1.0):
        mouse("move", App.Vector(vector.x * t, vector.y * t, vector.z * t))
        QtWidgets.QApplication.processEvents()
    mouse("press", vector)
    mouse("release", vector)


def real_input(*args):
    """Prawdziwe zdarzenia myszy przez serwer X (tests/xinput.py); False, gdy niedostępne."""
    import subprocess
    py = os.environ.get("CADRIBBON_XINPUT_PY")
    if not py:
        return False
    subprocess.Popen([py, os.path.join(os.environ["CADRIBBON_TESTS_DIR"], "xinput.py")] + [str(a) for a in args])
    return True


def real_click(widget, pos, button=1):
    g = widget.mapToGlobal(pos)
    return real_input("click", g.x(), g.y(), button)


def real_move(widget, pos):
    g = widget.mapToGlobal(pos)
    return real_input("move", g.x(), g.y())


def real_drag(widget, pos, dx, dy, button=1):
    g = widget.mapToGlobal(pos)
    return real_input("drag", g.x(), g.y(), dx, dy, button)


def press_key(key):
    ev = QtGui.QKeyEvent(QtCore.QEvent.KeyPress, key, QtCore.Qt.NoModifier)
    QtWidgets.QApplication.sendEvent(Gui.getMainWindow(), ev)


def objects(type_id):
    doc = App.ActiveDocument
    return [o for o in doc.Objects if o.isDerivedFrom(type_id)] if doc else []


# --------------------------------------------------------------------------- #
# przebieg
# --------------------------------------------------------------------------- #
def _finish():
    result = {"name": NAME, "checks": _checks[0], "fails": _fails}
    with open(os.path.join(OUT, NAME + ".result.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False)
    _log.close()
    for doc in list(App.listDocuments().values()):
        try:
            if Gui.getDocument(doc.Name).getInEdit():
                Gui.getDocument(doc.Name).resetEdit()
        except Exception:
            pass
        App.closeDocument(doc.Name)
    # prawdziwe zamknięcie okna – tak jak użytkownik (FreeCAD zapisuje wtedy stan pasków)
    Gui.getMainWindow().close()


def _run_step(i):
    if i >= len(_steps):
        _finish()
        return
    delay, fn = _steps[i]

    def go():
        try:
            fn()
        except Exception:
            check(False, "wyjątek w kroku %s:\n%s" % (fn.__name__, traceback.format_exc()))
        _run_step(i + 1)

    QtCore.QTimer.singleShot(delay, go)


def run(timeout_s=30):
    """Czeka na gotowe okno (i wstążkę, jeśli dodatek jest zainstalowany), potem wykonuje kroki."""
    def wait(tries=0):
        mw = Gui.getMainWindow()
        ready = mw is not None and mw.isVisible() and Gui.activeWorkbench() is not None
        if ready and (not EXPECT_ADDON or ribbon() is not None):
            mw.showMaximized()
            _run_step(0)
        elif tries > timeout_s * 5:
            check(False, "FreeCAD/wstążka nie wystartowały w %d s" % timeout_s)
            _finish()
        else:
            QtCore.QTimer.singleShot(200, lambda: wait(tries + 1))

    QtCore.QTimer.singleShot(1000, wait)
