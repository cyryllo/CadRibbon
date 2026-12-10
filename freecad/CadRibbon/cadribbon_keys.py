# -*- coding: utf-8 -*-
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
"""Skróty klawiszowe jak w Fusion 360.

Klawisz jest przechwytywany, zanim dotrze do skrótów FreeCAD (filtr zdarzeń aplikacji),
więc ustawienia skrótów użytkownika nie są zmieniane – po wyłączeniu opcji lub usunięciu
dodatku wszystko działa jak wcześniej. Nie działa podczas wpisywania tekstu w pola.
"""

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtWidgets

SEARCH = "@search"
FINISH_AND_EXTRUDE = "@finish_extrude"

# w trakcie edycji szkicu (H i V zostają z FreeCAD: poziomo / pionowo)
SKETCH_KEYS = {
    "L": "Sketcher_CreateLine",
    "C": "Sketcher_CreateCircle",
    "R": "Sketcher_CreateRectangle",
    "D": "Sketcher_Dimension",
    "T": "Sketcher_Trimming",
    "O": "Sketcher_Offset",
    "X": "Sketcher_ToggleConstruction",
    "P": "Sketcher_Projection",
    "E": FINISH_AND_EXTRUDE,
    "S": SEARCH,
}
# Part Design poza szkicem
MODEL_KEYS = {
    "E": "PartDesign_Pad",
    "H": "PartDesign_Hole",
    "F": "PartDesign_Fillet",
    "M": "Std_TransformManip",
    "I": "Std_Measure",
    "S": SEARCH,
}
# pozostałe workbenche: tylko wyszukiwarka
OTHER_KEYS = {"S": SEARCH}
MODEL_WORKBENCHES = {"PartDesignWorkbench", "SketcherWorkbench"}

_router = None


def enabled():
    return App.ParamGet("User parameter:BaseApp/Preferences/Mod/CadRibbon").GetBool("FusionKeys", True)


def in_sketch_edit():
    gdoc = Gui.ActiveDocument
    vp = gdoc.getInEdit() if gdoc is not None else None
    obj = getattr(vp, "Object", None) if vp is not None else None
    return obj is not None and obj.isDerivedFrom("Sketcher::SketchObject")


def current_keys():
    """Mapa klawisz -> akcja dla bieżącego kontekstu."""
    if not enabled():
        return {}
    if in_sketch_edit():
        return SKETCH_KEYS
    try:
        from . import cadribbon_ui
        wb = cadribbon_ui.workbench_name(Gui.activeWorkbench())
    except Exception:
        wb = ""
    return MODEL_KEYS if wb in MODEL_WORKBENCHES else OTHER_KEYS


def key_for(command):
    """Klawisz Fusion przypisany komendzie w bieżącym kontekście (do podpowiedzi), albo ''."""
    for key, action in current_keys().items():
        if action == command:
            return key
    return ""


def finish_and_extrude():
    """E w szkicu (jak w Fusion): zamknij szkic i od razu wyciągnij go."""
    gdoc = Gui.ActiveDocument
    vp = gdoc.getInEdit() if gdoc is not None else None
    sketch = getattr(vp, "Object", None)
    if sketch is None:
        return
    gdoc.resetEdit()
    App.ActiveDocument.recompute()

    def pad():
        Gui.Selection.clearSelection()
        Gui.Selection.addSelection(sketch)
        Gui.runCommand("PartDesign_Pad", 0)

    QtCore.QTimer.singleShot(0, pad)  # po powrocie z edycji szkicu (zmiana workbencha)


def _text_input_focused():
    w = QtWidgets.QApplication.focusWidget()
    if w is None:
        return False
    if isinstance(w, (QtWidgets.QLineEdit, QtWidgets.QAbstractSpinBox,
                      QtWidgets.QTextEdit, QtWidgets.QPlainTextEdit)):
        return True
    return isinstance(w, QtWidgets.QComboBox) and w.isEditable()


def _letter(ev):
    key = ev.key()
    code = key.value if hasattr(key, "value") else int(key)
    if 0x41 <= code <= 0x5A:  # A–Z
        return chr(code)
    return None


class KeyRouter(QtCore.QObject):
    def __init__(self, mw):
        super().__init__(mw)
        self.mw = mw
        self.last = None  # ostatnio uruchomiona akcja (diagnostyka, testy)

    def eventFilter(self, obj, ev):
        etype = ev.type()
        if etype != QtCore.QEvent.ShortcutOverride and etype != QtCore.QEvent.KeyPress:
            return False
        mods = ev.modifiers() & ~QtCore.Qt.KeypadModifier
        if mods != QtCore.Qt.NoModifier:
            return False
        letter = _letter(ev)
        if letter is None:
            return False
        app = QtWidgets.QApplication
        if app.activePopupWidget() is not None or app.activeModalWidget() is not None:
            return False
        if not isinstance(obj, QtWidgets.QWidget) or obj.window() is not self.mw or _text_input_focused():
            return False  # tylko klawisze w oknie głównym (nie w dialogach), nie przy wpisywaniu tekstu
        action = current_keys().get(letter)
        if action is None:
            return False
        if etype == QtCore.QEvent.ShortcutOverride:
            ev.accept()  # skrót FreeCAD na tym klawiszu nie zadziała – obsłużymy go sami
            return True
        if not ev.isAutoRepeat():
            QtCore.QTimer.singleShot(0, lambda: self.run(action))
        return True

    def run(self, action):
        self.last = action
        if action == SEARCH:
            from . import cadribbon_search
            cadribbon_search.open_search()
        elif action == FINISH_AND_EXTRUDE:
            finish_and_extrude()
        else:
            from . import cadribbon_ui
            cadribbon_ui.run_command(action)


def install(mw):
    global _router
    if _router is None:
        _router = KeyRouter(mw)
        QtWidgets.QApplication.instance().installEventFilter(_router)
    return _router
