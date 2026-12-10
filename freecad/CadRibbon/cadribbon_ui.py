# -*- coding: utf-8 -*-
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
"""CadRibbon: wstążka z zakładkami i grupami komend dla FreeCAD.

Układ (zakładki -> grupy -> komendy) pochodzi z ribbon_layout.json.
Każdy przycisk wywołuje istniejącą komendę FreeCAD.
"""

import html
import json
import os
from functools import partial

import FreeCAD as App
import FreeCADGui as Gui

from .cadribbon_i18n import tr
from PySide import QtCore, QtGui, QtWidgets

HERE = os.path.dirname(os.path.abspath(__file__))
PARAM_PATH = "User parameter:BaseApp/Preferences/Mod/CadRibbon"
TOOLBAR_NAME = "CadRibbon"
TOOLBAR_PARAMS = "User parameter:BaseApp/MainWindow/Toolbars"

# Komendy niezaładowanego jeszcze workbencha rejestruje dopiero jego aktywacja.
WORKBENCH_BY_PREFIX = (
    ("PartDesign_", "PartDesignWorkbench"),
    ("Sketcher_", "SketcherWorkbench"),
    ("Assembly_", "AssemblyWorkbench"),
    ("Surface_", "SurfaceWorkbench"),
    ("Part_", "PartWorkbench"),
    ("Spreadsheet_", "SpreadsheetWorkbench"),
)

CADRIBBON_VERSION = "0.16.0"
ICON_SIZES = ((tr("Małe"), 34), (tr("Średnie"), 40), (tr("Duże"), 48))
# opcje: (klucz, opis, parametr, domyślna wartość parametru, opis odwrotny do parametru, metoda po zmianie)
OPTIONS = (
    ("keys", tr("Skróty jak w Fusion (E, H, F, M, I; w szkicu R, D, O, X; U szukaj)"), "FusionKeys", True, False, None),
    ("radial", tr("Okrągłe menu pod prawym przyciskiem w widoku 3D"), "RadialMenu", True, False, None),
    ("labels", tr("Podpisy pod ikonami"), "ShowLabels", False, False, "build_pages"),
    ("classic", tr("Pokaż klasyczne paski narzędzi"), "HideToolbars", True, True, "apply_toolbars"),
    ("watchers", tr("Podpowiedzi komend w panelu zadań"), "HideTaskWatchers", True, True, "apply_task_watchers"),
    ("task_style", tr("Nowy wygląd okna zadań"), "StyleTaskPanel", True, False, "apply_task_style"),
    ("timeline", tr("Oś czasu (historia projektu) na dole okna"), "ShowTimeline", True, False, "apply_timeline"),
)
DEFAULT_ICON_SIZE = 40
QUICK_ICON_SIZE = 26
ICON_SIZE_PARAM = "RibbonIconSize"  # nowa nazwa: stare „IconSize” (domyślnie 28) jest pomijane

# szybki dostęp na lewo od zakładek: (ikona, komenda, podpis); None = separator
QUICK_ACCESS = (
    ("home", "Start_Start", tr("Strona startowa")),
    ("file_new", "Std_New", tr("Nowy projekt")),
    ("file_open", "Std_Open", tr("Otwórz projekt")),
    ("save", "Std_Save", tr("Zapisz")),
    (None, None, None),
    ("undo", "Std_Undo", tr("Cofnij")),
    ("redo", "Std_Redo", tr("Ponów")),
    (None, None, None),
)

# Workbenche obsłużone przez stałe zakładki; dla pozostałych powstaje zakładka z ich pasków.
STATIC_WORKBENCHES = {"PartDesignWorkbench", "SketcherWorkbench", "NoneWorkbench", "StartWorkbench"}
# Paski wspólne dla wszystkich workbenchy – są w szybkim dostępie i w menu.
GLOBAL_TOOLBARS = {"File", "Edit", "Clipboard", "Workbench", "Macro", "View", "Individual Views",
                   "Structure", "Help", "Navigation"}

_ribbon = None


def option_checked(key):
    """Czy opcja (w sensie opisu w menu) jest włączona."""
    for k, _label, param, default, inverted, _apply in OPTIONS:
        if k == key:
            value = params().GetBool(param, default)
            return (not value) if inverted else value
    raise KeyError(key)


def help_menu(mw):
    """Menu Pomoc FreeCAD (nazwa obiektu jest nietłumaczona); w razie czego ostatnie menu."""
    menus = [a.menu() for a in mw.menuBar().actions() if a.menu() is not None]
    for m in menus:
        if m.objectName().replace("&", "").lower() == "help":
            return m
    return menus[-1] if menus else None


def remember_hidden_toolbars(names):
    """Lista pasków ukrywanych przez wstążkę – do naprawy konfiguracji przy starcie."""
    p = params()
    known = set(filter(None, p.GetString("HiddenToolbars", "").split(";")))
    merged = known | set(filter(None, names))
    if merged != known:
        p.SetString("HiddenToolbars", ";".join(sorted(merged)))


def repair_toolbar_params():
    """Przy starcie (zanim FreeCAD pokaże paski): paski, które ukrywała wstążka, muszą być
    w konfiguracji zapisane jako widoczne – gdyby poprzednie wyjście zapisało je jako ukryte."""
    names = filter(None, params().GetString("HiddenToolbars", "").split(";"))
    p = App.ParamGet(TOOLBAR_PARAMS)
    for name in names:
        p.SetBool(name, True)
_silent_workbench = None  # workbench aktywowany przez wstążkę „po cichu” (bez przełączania zakładki)


# --------------------------------------------------------------------------- #
# pomocnicze
# --------------------------------------------------------------------------- #
def params():
    return App.ParamGet(PARAM_PATH)


_dark = None


def is_dark():
    """Motywy FreeCAD ustawiają kolory arkuszem stylów, nie paletą Qt,
    więc sprawdzamy faktyczny kolor narysowanego paska menu."""
    global _dark
    if _dark is None:
        try:
            img = Gui.getMainWindow().menuBar().grab().toImage()
            _dark = img.pixelColor(2, 2).lightness() < 128
        except Exception:
            color = QtWidgets.QApplication.palette().color(QtGui.QPalette.Window)
            _dark = color.lightness() < 128
    return _dark


def workbench_name(wb):
    try:
        return wb.name()
    except Exception:  # w trakcie przełączania Python-owy workbench bywa niekompletny
        return type(wb).__name__


def icon(name):
    return QtGui.QIcon(os.path.join(HERE, "icons", "dark" if is_dark() else "light", name))


def default_layout():
    with open(os.path.join(HERE, "ribbon_layout.json"), encoding="utf-8") as f:
        return json.load(f)


def user_layout_path():
    """Układ zmieniony przez użytkownika (edytor w oknie ustawień) – poza katalogiem dodatku,
    więc aktualizacja dodatku go nie nadpisuje."""
    return os.path.join(App.getUserAppDataDir(), "CadRibbon", "ribbon_layout.user.json")


def load_layout():
    path = user_layout_path()
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                layout = json.load(f)
            if layout.get("tabs") and layout.get("commands"):
                return layout
        except Exception as exc:
            App.Console.PrintWarning("CadRibbon: nie wczytano układu użytkownika (%s), używam domyślnego\n" % exc)
    return default_layout()


def save_user_layout(layout):
    path = user_layout_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(layout, f, ensure_ascii=False, indent=1)


def reset_user_layout():
    path = user_layout_path()
    if os.path.exists(path):
        os.remove(path)


def command_icon(spec):
    """Ikona komendy: z naszego zestawu, a dla komend dodanych przez użytkownika – ikona FreeCAD."""
    if spec.get("icon"):
        return icon(spec["icon"])
    base, index = split_command(spec["command"])
    cmd = Gui.Command.get(base)
    try:
        acts = [a for a in (cmd.getAction() if cmd else []) or [] if a is not None and not a.isSeparator()]
        if acts:
            return acts[min(index, len(acts) - 1)].icon()
    except Exception:
        pass
    return QtGui.QIcon()


def split_command(name):
    """„Komenda#2” = wariant nr 2 komendy grupowej (np. prostopadłościan w PartDesign)."""
    base, _, index = name.partition("#")
    return base, int(index) if index else 0


def ensure_command(name):
    """Zwraca komendę FreeCAD; jeśli trzeba, aktywuje workbench, który ją rejestruje."""
    name = split_command(name)[0]
    cmd = Gui.Command.get(name)
    if cmd is not None:
        return cmd
    available = Gui.listWorkbenches()
    for prefix, workbench in WORKBENCH_BY_PREFIX:
        if name.startswith(prefix) and workbench in available:
            global _silent_workbench
            _silent_workbench = workbench
            Gui.activateWorkbench(workbench)
            return Gui.Command.get(name)
    return None


# Komendy, które mają sens na pustej bryle: bez aktywnej bryły wstążka najpierw
# zakłada komponent (jak w Fusion), zamiast zostawiać wyszarzony przycisk.
AUTO_COMPONENT = {
    "PartDesign_CompPrimitiveAdditive", "PartDesign_Plane", "PartDesign_Line", "PartDesign_Point",
    "PartDesign_CoordinateSystem", "PartDesign_SubShapeBinder",
}


def _bodies():
    doc = App.ActiveDocument
    return [o for o in doc.Objects if o.isDerivedFrom("PartDesign::Body")] if doc else []


def _active_body():
    gdoc = Gui.ActiveDocument
    try:
        return gdoc.ActiveView.getActiveObject("pdbody") if gdoc else None
    except Exception:
        return None


def needs_component(base):
    """Czy przed komendą trzeba założyć komponent lub aktywować jedyną bryłę."""
    return base in AUTO_COMPONENT and _active_body() is None and len(_bodies()) <= 1


def prepare_body():
    bodies = _bodies()
    if bodies:  # jedna, nieaktywna bryła – aktywuj ją
        Gui.ActiveDocument.ActiveView.setActiveObject("pdbody", bodies[0])
    else:
        Gui.runCommand("CadRibbon_NewComponent", 0)


def run_command(name):
    if ensure_command(name) is None:
        App.Console.PrintWarning("CadRibbon: komenda %s jest niedostępna\n" % name)
        return
    base, index = split_command(name)
    if needs_component(base):
        prepare_body()
    try:
        from . import cadribbon_radial
        cadribbon_radial.remember(name)  # „Powtórz” w menu pod prawym przyciskiem
    except Exception:
        pass
    Gui.runCommand(base, index)


def command_state(name):
    """(aktywna, skrót) – komendy jeszcze niezarejestrowane traktujemy jako aktywne."""
    base = split_command(name)[0]
    cmd = Gui.Command.get(base)
    if cmd is None:
        return True, ""
    try:
        shortcut = cmd.getShortcut() or ""
        try:
            from . import cadribbon_keys
            shortcut = cadribbon_keys.key_for(name) or cadribbon_keys.key_for(base) or shortcut
        except Exception:
            pass
        if needs_component(base):
            return True, shortcut  # run_command najpierw założy komponent
        return bool(cmd.isActive()), shortcut
    except Exception:
        return True, ""


def command_tooltip(label, name):
    text, shortcut = "", ""
    cmd = Gui.Command.get(split_command(name)[0])
    if cmd is not None:
        try:
            info = cmd.getInfo()
            text = info.get("toolTip") or info.get("statusTip") or ""
            shortcut = command_state(name)[1]
        except Exception:
            pass
    out = "<b>%s</b>" % html.escape(label)
    if shortcut:
        out += "&nbsp;&nbsp;<span style='color:gray'>%s</span>" % html.escape(shortcut)
    if text and text != label:
        out += "<br>%s" % text
    out += "<br><span style='color:gray'>%s</span>" % html.escape(name)
    return out


def stylesheet():
    dark = is_dark()
    accent = "#5ea6f5" if dark else "#1f6fd1"
    line = "rgba(255,255,255,0.12)" if dark else "rgba(0,0,0,0.13)"
    hover = "rgba(255,255,255,0.08)" if dark else "rgba(0,0,0,0.06)"
    pressed = "rgba(255,255,255,0.16)" if dark else "rgba(0,0,0,0.12)"
    menu_icon = menu_icon_size()
    return """
QToolBar#CadRibbon { border: none; padding: 0px; margin: 0px; spacing: 0px; }
#CadRibbonRoot QTabBar::tab { background: transparent; border: none; border-bottom: 2px solid transparent;
    padding: 5px 16px; margin: 0px; font-weight: 600; min-width: 0px; }
#CadRibbonRoot QTabBar::tab:selected { color: %(accent)s; border-bottom: 2px solid %(accent)s; }
#CadRibbonRoot QTabBar::tab:hover:!selected { background: %(hover)s; }
#CadRibbonRoot QToolButton#CadRibbonCmd { border: 1px solid transparent; border-radius: 5px; padding: 3px;
    background: transparent; }
#CadRibbonRoot QToolButton#CadRibbonCmd:hover { background: %(hover)s; border-color: %(line)s; }
#CadRibbonRoot QToolButton#CadRibbonCmd:pressed { background: %(pressed)s; }
#CadRibbonRoot QToolButton#CadRibbonGroup { border: none; border-radius: 4px; padding: 1px 7px;
    font-size: 8pt; font-weight: 600; background: transparent; }
#CadRibbonRoot QToolButton#CadRibbonGroup:hover { background: %(hover)s; }
#CadRibbonRoot QToolButton#CadRibbonGroup::menu-indicator { image: none; width: 0px; }
#CadRibbonRoot QFrame#CadRibbonSep { background: %(line)s; border: none; }
#CadRibbonRoot QMenu { icon-size: %(menu_icon)dpx; }
#CadRibbonRoot QToolButton#CadRibbonSearchBtn { border: 1px solid %(line)s; border-radius: 6px;
    padding: 2px 10px 2px 6px; color: gray; background: transparent; }
#CadRibbonRoot QToolButton#CadRibbonSearchBtn:hover { border-color: %(accent)s; }
#CadRibbonRoot QFrame#CadRibbonBar { border-bottom: 1px solid %(line)s; }
""" % dict(accent=accent, line=line, hover=hover, pressed=pressed, menu_icon=menu_icon)


def menu_icon_size():
    """Ikony w listach rozwijanych rosną razem z ikonami wstążki (40 px -> 28 px)."""
    return int(round(params().GetInt(ICON_SIZE_PARAM, DEFAULT_ICON_SIZE) * 0.7))


def task_stylesheet():
    """Delikatny lifting panelu zadań (parametry operacji): karty, pola, wyraźne OK.
    Ustawiany tylko na widżecie panelu, więc reszta programu zostaje bez zmian."""
    if is_dark():
        c = dict(head="#3a414b", content="#2f353d", border="rgba(255,255,255,0.11)", field="#262b31",
                 accent="#5ea6f5", ok="#2f7fe0", ok_hover="#3d8bea")
    else:
        c = dict(head="#e7ecf2", content="#f8fafc", border="rgba(0,0,0,0.13)", field="#ffffff",
                 accent="#1f6fd1", ok="#1f6fd1", ok_hover="#2b7be0")
    return """
QSint--ActionPanel { background: transparent; }
QSint--TaskHeader { background: %(head)s; border: 1px solid %(border)s; border-bottom: none;
    border-top-left-radius: 8px; border-top-right-radius: 8px; }
QSint--TaskHeader QLabel, QSint--ActionLabel { background: transparent; border: none; font-weight: 600; }
QFrame[class="separator"] { background: %(border)s; border: none; max-height: 1px; }
QFrame[class="content"] { background: %(content)s; border: 1px solid %(border)s; border-top: none;
    border-bottom-left-radius: 8px; border-bottom-right-radius: 8px; }
QComboBox, QAbstractSpinBox, QLineEdit { background: %(field)s; border: 1px solid %(border)s;
    border-radius: 4px; padding: 2px 5px; min-height: 20px; }
QComboBox:focus, QAbstractSpinBox:focus, QLineEdit:focus, QComboBox:hover, QAbstractSpinBox:hover {
    border-color: %(accent)s; }
QAbstractSpinBox QLineEdit { background: transparent; border: none; padding: 0px; }
QGroupBox { background: transparent; border: 1px solid %(border)s; border-radius: 6px;
    margin-top: 1.1em; padding-top: 6px; }
QGroupBox::title { subcontrol-origin: margin; left: 8px; top: 0px; padding: 0px 4px; background: transparent; }
QPushButton { background: %(head)s; border: 1px solid %(border)s; border-radius: 5px; padding: 5px 14px; }
QPushButton:hover { border-color: %(accent)s; }
QPushButton[cadribbon="ok"] { background: %(ok)s; border: 1px solid %(ok)s; color: #ffffff; font-weight: 600; }
QPushButton[cadribbon="ok"]:hover { background: %(ok_hover)s; }
""" % c


def separator():
    sep = QtWidgets.QFrame()
    sep.setObjectName("CadRibbonSep")
    sep.setFixedWidth(1)
    sep.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Expanding)
    return sep


# --------------------------------------------------------------------------- #
# widżety
# --------------------------------------------------------------------------- #
class CommandButton(QtWidgets.QToolButton):
    def __init__(self, spec, icon_size, show_label, parent=None):
        super().__init__(parent)
        self.setObjectName("CadRibbonCmd")
        self.label = tr(spec["label"])
        self.command = spec["command"]
        self.setIcon(command_icon(spec))
        self.setIconSize(QtCore.QSize(icon_size, icon_size))
        self.setText(self.label)
        self.setAutoRaise(True)
        self.setFocusPolicy(QtCore.Qt.NoFocus)
        if show_label:
            self.setToolButtonStyle(QtCore.Qt.ToolButtonTextUnderIcon)
            self.setMaximumWidth(icon_size + 48)
        else:
            self.setToolButtonStyle(QtCore.Qt.ToolButtonIconOnly)
        self.clicked.connect(partial(run_command, self.command))

    def event(self, ev):
        if ev.type() == QtCore.QEvent.ToolTip:
            self.setToolTip(command_tooltip(self.label, self.command))
        return super().event(ev)


class RibbonGroup(QtWidgets.QWidget):
    def __init__(self, group, commands, icon_size, show_label, parent=None):
        super().__init__(parent)
        box = QtWidgets.QVBoxLayout(self)
        box.setContentsMargins(6, 2, 6, 1)
        box.setSpacing(1)

        row = QtWidgets.QHBoxLayout()
        row.setSpacing(1)
        self.buttons = []
        for key in group["primary"]:
            btn = CommandButton(commands[key], icon_size, show_label, self)
            row.addWidget(btn, 0, QtCore.Qt.AlignTop)
            self.buttons.append(btn)
        box.addLayout(row)
        box.addStretch(1)

        self.menu = QtWidgets.QMenu(self)
        self.menu.setToolTipsVisible(True)
        self.entries = []
        for key in group["items"]:
            spec = commands[key]
            act = self.menu.addAction(command_icon(spec), tr(spec["label"]))
            act.setToolTip(spec["command"])
            act.triggered.connect(partial(run_command, spec["command"]))
            self.entries.append((act, spec))
        self.menu.aboutToShow.connect(self.refresh_menu)

        label = QtWidgets.QToolButton(self)
        label.setObjectName("CadRibbonGroup")
        label.setText(tr(group["label"]) + "  ▾")
        label.setPopupMode(QtWidgets.QToolButton.InstantPopup)
        label.setMenu(self.menu)
        label.setFocusPolicy(QtCore.Qt.NoFocus)
        box.addWidget(label, 0, QtCore.Qt.AlignHCenter)

    def refresh_menu(self):
        for act, spec in self.entries:
            active, shortcut = command_state(spec["command"])
            act.setEnabled(active)
            act.setText(tr(spec["label"]) + ("\t" + shortcut if shortcut else ""))

    def refresh_buttons(self):
        for btn in self.buttons:
            active, _ = command_state(btn.command)
            if btn.isEnabled() != active:
                btn.setEnabled(active)


_workbench_icons = None


def workbench_icon(name, index):
    """Nasza ikona dla komendy workbencha (CAM, złożenia) albo None – wtedy zostaje ikona FreeCAD."""
    global _workbench_icons
    if _workbench_icons is None:
        try:
            with open(os.path.join(HERE, "workbench_icons.json"), encoding="utf-8") as f:
                _workbench_icons = json.load(f)
        except Exception:
            _workbench_icons = {}
    file = _workbench_icons.get("%s#%d" % (name, index)) or (_workbench_icons.get(name) if index == 0 else None)
    return icon(file) if file else None


class ActionButton(QtWidgets.QToolButton):
    """Przycisk z akcją FreeCAD, ale z własną ikoną (FreeCAD odświeża ikonę akcji przy zmianie stanu)."""

    def __init__(self, action, own_icon, parent=None):
        super().__init__(parent)
        self.own_icon = own_icon
        self.setDefaultAction(action)
        self._apply_icon()

    def _apply_icon(self):
        if self.own_icon is not None:
            self.setIcon(self.own_icon)

    def actionEvent(self, ev):
        super().actionEvent(ev)
        self._apply_icon()


def _proxy(menu, action, own_icon):
    """Pozycja menu z własną ikoną, która uruchamia akcję FreeCAD."""
    proxy = menu.addAction(own_icon or action.icon(), action.text().replace("&", ""))
    proxy.setToolTip(action.toolTip())
    proxy.triggered.connect(lambda *_: action.trigger())
    menu.aboutToShow.connect(lambda: proxy.setEnabled(action.isEnabled()))
    return proxy


class WorkbenchGroup(QtWidgets.QWidget):
    """Grupa zbudowana z paska narzędzi workbencha (np. CAM): akcje FreeCAD (stan aktywności i skróty
    jak na klasycznym pasku), ikony z naszego zestawu tam, gdzie je mamy."""

    MAX_BUTTONS = 6

    def __init__(self, title, commands, icon_size, show_label, parent=None):
        super().__init__(parent)
        box = QtWidgets.QVBoxLayout(self)
        box.setContentsMargins(6, 2, 6, 1)
        box.setSpacing(1)
        row = QtWidgets.QHBoxLayout()
        row.setSpacing(1)
        entries = []
        for name in commands:
            cmd = Gui.Command.get(name)
            acts = [a for a in (cmd.getAction() if cmd is not None else []) or []
                    if a is not None and not a.isSeparator()]
            if acts:
                entries.append((name, acts))
        self.buttons = []
        for name, acts in entries[:self.MAX_BUTTONS]:
            btn = ActionButton(acts[0], workbench_icon(name, 0), self)
            btn.setObjectName("CadRibbonCmd")
            btn.setIconSize(QtCore.QSize(icon_size, icon_size))
            btn.setAutoRaise(True)
            btn.setFocusPolicy(QtCore.Qt.NoFocus)
            if show_label:
                btn.setToolButtonStyle(QtCore.Qt.ToolButtonTextUnderIcon)
                btn.setMaximumWidth(icon_size + 48)
            else:
                btn.setToolButtonStyle(QtCore.Qt.ToolButtonIconOnly)
            if len(acts) > 1:  # komenda z wariantami (np. Wiercenie / Frezowanie gwintów)
                menu = QtWidgets.QMenu(btn)
                for i, a in enumerate(acts):
                    _proxy(menu, a, workbench_icon(name, i))
                btn.setMenu(menu)
                btn.setPopupMode(QtWidgets.QToolButton.MenuButtonPopup)
            row.addWidget(btn, 0, QtCore.Qt.AlignTop)
            self.buttons.append(btn)
        box.addLayout(row)
        box.addStretch(1)

        self.menu = QtWidgets.QMenu(self)
        for name, acts in entries:
            if len(acts) > 1:
                sub = self.menu.addMenu(workbench_icon(name, 0) or acts[0].icon(), acts[0].text().replace("&", ""))
                for i, a in enumerate(acts):
                    _proxy(sub, a, workbench_icon(name, i))
            else:
                _proxy(self.menu, acts[0], workbench_icon(name, 0))
        label = QtWidgets.QToolButton(self)
        label.setObjectName("CadRibbonGroup")
        label.setText(title.upper() + "  \u25be")
        label.setPopupMode(QtWidgets.QToolButton.InstantPopup)
        label.setMenu(self.menu)
        label.setFocusPolicy(QtCore.Qt.NoFocus)
        box.addWidget(label, 0, QtCore.Qt.AlignHCenter)
        self.empty = not entries


class Ribbon(QtWidgets.QFrame):
    def __init__(self, mw, toolbar):
        super().__init__()
        self.setObjectName("CadRibbonRoot")
        self.mw = mw
        self.toolbar = toolbar
        self.layout_data = load_layout()
        self.hidden_toolbars = []
        self.ever_hidden = set()
        self.task_style_applied = False
        self.in_sketch = False
        self.tab_before_sketch = None
        self.dynamic_wb = None

        root = QtWidgets.QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        bar = QtWidgets.QFrame(self)
        bar.setObjectName("CadRibbonBar")
        top = QtWidgets.QHBoxLayout(bar)
        top.setContentsMargins(4, 0, 6, 0)
        top.setSpacing(6)
        self.quick = []
        for icon_name, command, label in QUICK_ACCESS:
            if command is None:
                top.addWidget(separator())
                continue
            btn = CommandButton({"label": label, "command": command, "icon": icon_name + ".svg"}, QUICK_ICON_SIZE, False, bar)
            btn.setObjectName("CadRibbonCmd")
            top.addWidget(btn)
            self.quick.append(btn)
        top.addSpacing(4)
        self.tabs = QtWidgets.QTabBar(bar)
        self.tabs.setDrawBase(False)
        self.tabs.setExpanding(False)
        self.tabs.setFocusPolicy(QtCore.Qt.NoFocus)
        for tab in self.layout_data["tabs"]:
            self.tabs.setTabData(self.tabs.addTab(tr(tab["label"])), tab["id"])
        top.addWidget(self.tabs)
        top.addStretch(1)

        self.search_btn = QtWidgets.QToolButton(bar)
        self.search_btn.setObjectName("CadRibbonSearchBtn")
        self.search_btn.setIcon(icon("search.svg"))
        self.search_btn.setText(tr("Szukaj komendy        U"))
        self.search_btn.setToolButtonStyle(QtCore.Qt.ToolButtonTextBesideIcon)
        self.search_btn.setToolTip(tr("Wyszukiwarka komend (klawisz U)"))
        self.search_btn.setFocusPolicy(QtCore.Qt.NoFocus)
        self.search_btn.clicked.connect(self.open_search)
        top.addWidget(self.search_btn)
        self.help_btn = QtWidgets.QToolButton(bar)
        self.help_btn.setObjectName("CadRibbonCmd")
        self.help_btn.setIcon(icon("help.svg"))
        self.help_btn.setIconSize(QtCore.QSize(QUICK_ICON_SIZE, QUICK_ICON_SIZE))
        self.help_btn.setAutoRaise(True)
        self.help_btn.setFocusPolicy(QtCore.Qt.NoFocus)
        self.help_btn.setToolTip(tr("Ustawienia, skróty i informacje o wstążce"))
        self.help_btn.clicked.connect(lambda *_: self.open_about())
        top.addWidget(self.help_btn)
        self.wb_combo = QtWidgets.QComboBox(bar)
        self.wb_combo.setToolTip(tr("Środowisko pracy FreeCAD (workbench)"))
        self.wb_combo.setFocusPolicy(QtCore.Qt.NoFocus)
        self.fill_workbenches()
        self.wb_combo.activated.connect(self.on_workbench_chosen)
        top.addWidget(self.wb_combo)
        root.addWidget(bar)

        self.stack = QtWidgets.QStackedWidget(self)
        root.addWidget(self.stack)
        self.groups = []
        self.build_pages()
        self.tabs.currentChanged.connect(self.on_tab_changed)

        self.setStyleSheet(stylesheet())
        self.toolbar.setStyleSheet(stylesheet())
        self.setContextMenuPolicy(QtCore.Qt.DefaultContextMenu)

        self.timer = QtCore.QTimer(self)
        self.timer.setInterval(400)
        self.timer.timeout.connect(self.tick)
        self.timer.start()

    def reload_layout(self):
        """Po zmianie układu w edytorze: zakładki i strony od nowa, ta sama zakładka (jeśli istnieje)."""
        current = self.tabs.tabData(self.tabs.currentIndex())
        had_dynamic = self.dynamic_wb is not None
        self.remove_dynamic_tab()
        self.layout_data = load_layout()
        self.tabs.blockSignals(True)
        while self.tabs.count():
            self.tabs.removeTab(0)
        for tab in self.layout_data["tabs"]:
            self.tabs.setTabData(self.tabs.addTab(tr(tab["label"])), tab["id"])
        index = self.tab_index(current)
        self.tabs.setCurrentIndex(max(0, index))
        self.tabs.blockSignals(False)
        self.build_pages()
        if had_dynamic:
            self.update_workbench_tab(select=False)
        self.stack.setCurrentIndex(self.tabs.currentIndex())

    def open_search(self):
        from . import cadribbon_search
        cadribbon_search.open_search()

    # ---- budowa ----------------------------------------------------------- #
    def build_pages(self):
        current = self.tabs.tabData(self.tabs.currentIndex())
        had_dynamic = self.dynamic_wb is not None
        self.remove_dynamic_tab()
        while self.stack.count():
            page = self.stack.widget(0)
            self.stack.removeWidget(page)
            page.deleteLater()
        p = params()
        icon_size = p.GetInt(ICON_SIZE_PARAM, DEFAULT_ICON_SIZE)
        show_labels = p.GetBool("ShowLabels", False)
        commands = self.layout_data["commands"]
        self.groups = []
        for tab in self.layout_data["tabs"]:
            page = QtWidgets.QWidget()
            row = QtWidgets.QHBoxLayout(page)
            row.setContentsMargins(4, 3, 4, 2)
            row.setSpacing(0)
            page_groups = []
            for i, group in enumerate(tab["groups"]):
                if i:
                    row.addWidget(separator())
                g = RibbonGroup(group, commands, icon_size, show_labels, page)
                row.addWidget(g)
                page_groups.append(g)
            row.addWidget(separator())
            row.addStretch(1)
            self.stack.addWidget(page)
            self.groups.append(page_groups)
        self.stack.setCurrentIndex(max(0, self.tabs.currentIndex()))
        if had_dynamic:
            self.update_workbench_tab(select=False)
        index = self.tab_index(current)
        if index >= 0:
            self.tabs.setCurrentIndex(index)
            self.stack.setCurrentIndex(index)

    # ---- zakładka bieżącego workbencha (CAM, Draft, FEM…) ------------------ #
    def update_workbench_tab(self, select=True):
        global _silent_workbench
        wb = Gui.activeWorkbench()
        if wb is None:
            return
        name = workbench_name(wb)
        silent = _silent_workbench == name
        _silent_workbench = None
        if name in STATIC_WORKBENCHES:
            self.remove_dynamic_tab()
            return
        if name == self.dynamic_wb:
            return
        self.remove_dynamic_tab()
        if self.add_dynamic_tab(wb, name) and select and not silent:
            self.tabs.setCurrentIndex(self.tabs.count() - 1)

    def toolbar_title(self, key):
        for tb in self.mw.findChildren(QtWidgets.QToolBar):
            if tb.objectName() == key and tb.windowTitle():
                return tb.windowTitle()
        return key

    def add_dynamic_tab(self, wb, name):
        try:
            items = wb.getToolbarItems()
        except Exception:
            return False
        p = params()
        icon_size = p.GetInt(ICON_SIZE_PARAM, DEFAULT_ICON_SIZE)
        show_labels = p.GetBool("ShowLabels", False)
        inner = QtWidgets.QWidget()
        row = QtWidgets.QHBoxLayout(inner)
        row.setContentsMargins(4, 3, 4, 2)
        row.setSpacing(0)
        count = 0
        for key, commands in items.items():
            if key in GLOBAL_TOOLBARS:
                continue
            group = WorkbenchGroup(self.toolbar_title(key), [c for c in commands if c != "Separator"],
                                   icon_size, show_labels, inner)
            if group.empty:
                group.deleteLater()
                continue
            if count:
                row.addWidget(separator())
            row.addWidget(group)
            count += 1
        if not count:
            inner.deleteLater()
            return False
        row.addWidget(separator())
        row.addStretch(1)
        page = QtWidgets.QScrollArea()  # duże workbenche (Draft, BIM) mogą być szersze niż okno
        page.setWidget(inner)
        page.setWidgetResizable(True)
        page.setFrameShape(QtWidgets.QFrame.NoFrame)
        page.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        page.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
        page.setStyleSheet("QScrollArea { background: transparent; } QScrollArea > QWidget > QWidget { background: transparent; }")
        page.setMinimumHeight(inner.sizeHint().height())
        self.stack.addWidget(page)
        self.groups.append([])
        label = (getattr(wb, "MenuText", "") or name).upper()
        index = self.tabs.addTab(label)
        self.tabs.setTabData(index, "wb:" + name)
        self.tabs.setTabToolTip(index, tr("Narzędzia środowiska %s") % (getattr(wb, "MenuText", "") or name))
        self.dynamic_wb = name
        return True

    def remove_dynamic_tab(self):
        if not self.dynamic_wb:
            return
        index = self.tab_index("wb:" + self.dynamic_wb)
        self.dynamic_wb = None
        if index < 0:
            return
        was_current = self.tabs.currentIndex() == index
        page = self.stack.widget(index)
        self.stack.removeWidget(page)
        page.deleteLater()
        del self.groups[index]
        self.tabs.blockSignals(True)
        self.tabs.removeTab(index)
        if was_current:
            self.tabs.setCurrentIndex(0)
        self.tabs.blockSignals(False)
        self.stack.setCurrentIndex(self.tabs.currentIndex())

    def fill_workbenches(self):
        self.wb_combo.blockSignals(True)
        self.wb_combo.clear()
        items = []
        for name, wb in Gui.listWorkbenches().items():
            if name == "NoneWorkbench":
                continue
            items.append((getattr(wb, "MenuText", name) or name, name))
        for text, name in sorted(items, key=lambda t: t[0].lower()):
            self.wb_combo.addItem(text, name)
        self.sync_workbench()
        self.wb_combo.blockSignals(False)

    def sync_workbench(self):
        wb = Gui.activeWorkbench()
        if wb is None:
            return
        i = self.wb_combo.findData(workbench_name(wb))
        if i >= 0:
            self.wb_combo.blockSignals(True)
            self.wb_combo.setCurrentIndex(i)
            self.wb_combo.blockSignals(False)

    # ---- zdarzenia -------------------------------------------------------- #
    def on_tab_changed(self, index):
        self.stack.setCurrentIndex(index)
        self.tick()

    def on_workbench_chosen(self, index):
        name = self.wb_combo.itemData(index)
        if name:
            Gui.activateWorkbench(name)

    def on_workbench_activated(self, *_):
        # FreeCAD układa paski narzędzi nowego workbencha; poprawiamy to po nim.
        QtCore.QTimer.singleShot(0, self.apply_toolbars)
        QtCore.QTimer.singleShot(0, self.sync_workbench)
        QtCore.QTimer.singleShot(0, self.update_workbench_tab)
        QtCore.QTimer.singleShot(0, self.add_help_action)

    def tab_index(self, tab_id):
        for i in range(self.tabs.count()):
            if self.tabs.tabData(i) == tab_id:
                return i
        return -1

    def tick(self):
        try:
            # niektóre workbenche (np. przy pierwszym ładowaniu) pokazują paski z opóźnieniem
            if params().GetBool("HideToolbars", True) and any(
                    tb.isVisible() for tb in self.native_toolbars()):
                self.apply_toolbars()
            self.follow_sketch_mode()
            if not self.task_style_applied:
                self.apply_task_style()
            self.mark_task_ok_buttons()
            from . import cadribbon_task
            cadribbon_task.update(self.task_views())
            from . import cadribbon_timeline
            cadribbon_timeline.tick()
            for btn in self.quick:
                active, _ = command_state(btn.command)
                if btn.isEnabled() != active:
                    btn.setEnabled(active)
            index = self.stack.currentIndex()
            if 0 <= index < len(self.groups):
                for g in self.groups[index]:
                    g.refresh_buttons()
        except Exception as exc:  # timer nie może zalać konsoli wyjątkami
            App.Console.PrintLog("CadRibbon: %s\n" % exc)

    def follow_sketch_mode(self):
        editing = False
        doc = Gui.ActiveDocument
        if doc is not None:
            vp = doc.getInEdit()
            obj = getattr(vp, "Object", None) if vp is not None else None
            editing = obj is not None and obj.isDerivedFrom("Sketcher::SketchObject")
        if editing == self.in_sketch:
            return
        self.in_sketch = editing
        sketch_tab = self.tab_index("sketch")
        if sketch_tab < 0:
            return
        if editing:
            self.tab_before_sketch = self.tabs.currentIndex()
            self.tabs.setCurrentIndex(sketch_tab)
        elif self.tabs.currentIndex() == sketch_tab and self.tab_before_sketch is not None:
            self.tabs.setCurrentIndex(self.tab_before_sketch)

    # ---- paski narzędzi ---------------------------------------------------- #
    def native_toolbars(self):
        out = []
        for tb in self.mw.findChildren(QtWidgets.QToolBar):
            if tb.objectName().startswith(TOOLBAR_NAME):  # wstążka i oś czasu (CadRibbonTimeline)
                continue
            if self.mw.toolBarArea(tb) == QtCore.Qt.NoToolBarArea:
                continue  # np. paski w pasku stanu
            out.append(tb)
        return out

    def apply_toolbars(self):
        self.toolbar.show()
        self.toolbar.toggleViewAction().setVisible(True)
        if params().GetBool("HideToolbars", True):
            self.hidden_toolbars = [tb for tb in self.native_toolbars() if tb.isVisible()]
            for tb in self.hidden_toolbars:
                tb.hide()
                self.ever_hidden.add(tb.objectName())
        else:
            for tb in self.hidden_toolbars:
                tb.show()
            self.hidden_toolbars = []
        self.restore_toolbar_params()
        self.apply_task_watchers()

    def task_views(self):
        return [w for w in self.mw.findChildren(QtWidgets.QWidget)
                if w.metaObject().className() == "Gui::TaskView::TaskView"]

    def apply_task_style(self):
        on = params().GetBool("StyleTaskPanel", True)
        sheet = task_stylesheet() if on else ""
        for tv in self.task_views():
            if tv.styleSheet() != sheet:
                tv.setStyleSheet(sheet)
        from . import cadribbon_task
        if on:
            cadribbon_task.update(self.task_views())
        else:
            cadribbon_task.restore(self.task_views())
        self.task_style_applied = True

    def mark_task_ok_buttons(self):
        """Przycisk OK aktywnego okna zadań dostaje wyróżnienie (właściwość dla stylu)."""
        if not params().GetBool("StyleTaskPanel", True) or not Gui.Control.activeDialog():
            return
        for tv in self.task_views():
            for box in tv.findChildren(QtWidgets.QDialogButtonBox):
                ok = box.button(QtWidgets.QDialogButtonBox.Ok)
                if ok is not None and ok.property("cadribbon") != "ok":
                    ok.setProperty("cadribbon", "ok")
                    ok.style().unpolish(ok)
                    ok.style().polish(ok)

    def apply_task_watchers(self):
        """Ukrywa listy komend („Narzędzia do modelowania” itp.), które workbenche
        wstawiają do panelu zadań – dublują wstążkę starymi ikonami."""
        if params().GetBool("HideTaskWatchers", True):
            try:
                Gui.Control.clearTaskWatcher()
            except Exception:
                pass

    def restore_toolbar_params(self):
        """FreeCAD zapisuje widoczność pasków przy zmianie workbencha i przy wyjściu.
        Paski ukryte przez wstążkę zapisujemy z powrotem jako widoczne, żeby
        konfiguracja bez dodatku (lub z klasycznymi paskami) pozostała nietknięta."""
        p = App.ParamGet(TOOLBAR_PARAMS)
        for name in self.ever_hidden:
            if name:
                p.SetBool(name, True)
        remember_hidden_toolbars(self.ever_hidden)

    def eventFilter(self, obj, ev):
        """Zamknięcie okna: zanim FreeCAD zapisze stan pasków, pokazujemy ukryte –
        zapisze je jako widoczne niezależnie od kolejności zapisów przy wyjściu."""
        if obj is self.mw and ev.type() == QtCore.QEvent.Close and self.hidden_toolbars:
            for tb in self.hidden_toolbars:
                tb.show()
            self.restore_toolbar_params()
            QtCore.QTimer.singleShot(0, self.after_close_attempt)
        return False

    def after_close_attempt(self):
        if self.mw.isVisible():  # zamknięcie anulowane (np. pytanie o zapis) – chowamy z powrotem
            self.apply_toolbars()

    # ---- menu kontekstowe --------------------------------------------------- #
    def set_option(self, key, checked):
        """Zmiana opcji z menu lub okna ustawień: zapis i natychmiastowe zastosowanie."""
        for k, _label, param, default, inverted, apply in OPTIONS:
            if k == key:
                params().SetBool(param, (not checked) if inverted else checked)
                if apply:
                    getattr(self, apply)()
                return

    def apply_timeline(self):
        from . import cadribbon_timeline
        cadribbon_timeline.apply_visibility()

    def set_icon_size(self, size):
        params().SetInt(ICON_SIZE_PARAM, size)
        self.setStyleSheet(stylesheet())  # rozmiar ikon w listach rozwijanych
        self.build_pages()

    def open_about(self, tab=0):
        from . import cadribbon_about
        cadribbon_about.open_dialog(tab)

    def contextMenuEvent(self, ev):
        menu = QtWidgets.QMenu(self)
        actions = {}
        for key, label, *_ in OPTIONS:
            a = menu.addAction(label)
            a.setCheckable(True)
            a.setChecked(option_checked(key))
            actions[a] = key
        sizes = menu.addMenu(tr("Rozmiar ikon"))
        size_actions = {}
        for text, size in ICON_SIZES:
            a = sizes.addAction(text)
            a.setCheckable(True)
            a.setChecked(params().GetInt(ICON_SIZE_PARAM, DEFAULT_ICON_SIZE) == size)
            size_actions[a] = size
        menu.addSeparator()
        about = menu.addAction(icon("help.svg"), tr("Ustawienia, skróty i informacje…"))
        chosen = menu.exec_(ev.globalPos())
        if chosen in actions:
            self.set_option(actions[chosen], chosen.isChecked())
        elif chosen in size_actions:
            self.set_icon_size(size_actions[chosen])
        elif chosen is about:
            self.open_about()

    # ---- menu Pomoc --------------------------------------------------------- #
    def add_help_action(self):
        """Pozycja w menu Pomoc (FreeCAD przebudowuje menu przy zmianie workbencha)."""
        menu = help_menu(self.mw)
        if menu is None or any(a.objectName() == "CadRibbonAbout" for a in menu.actions()):
            return
        menu.addSeparator()
        act = menu.addAction(icon("help.svg"), "CadRibbon: ustawienia, skróty i informacje…")
        act.setObjectName("CadRibbonAbout")
        act.triggered.connect(lambda *_: self.open_about())


# --------------------------------------------------------------------------- #
# instalacja
# --------------------------------------------------------------------------- #
def install():
    global _ribbon
    if _ribbon is not None:
        return _ribbon
    mw = Gui.getMainWindow()
    toolbar = QtWidgets.QToolBar(tr("Wstążka (CadRibbon)"), mw)
    toolbar.setObjectName(TOOLBAR_NAME)
    toolbar.setMovable(False)
    toolbar.setFloatable(False)
    toolbar.setAllowedAreas(QtCore.Qt.TopToolBarArea)
    ribbon = Ribbon(mw, toolbar)
    toolbar.addWidget(ribbon)
    mw.addToolBarBreak(QtCore.Qt.TopToolBarArea)
    mw.addToolBar(QtCore.Qt.TopToolBarArea, toolbar)
    mw.workbenchActivated.connect(ribbon.on_workbench_activated)
    QtWidgets.QApplication.instance().aboutToQuit.connect(ribbon.restore_toolbar_params)
    mw.installEventFilter(ribbon)
    from . import cadribbon_keys
    cadribbon_keys.install(mw)
    from . import cadribbon_radial
    cadribbon_radial.install()
    from . import cadribbon_timeline
    cadribbon_timeline.install(mw)
    ribbon.apply_toolbars()
    ribbon.update_workbench_tab()
    ribbon.add_help_action()
    _ribbon = ribbon
    App.Console.PrintLog("CadRibbon: wstążka zainstalowana\n")
    return ribbon


def boot(attempt=0):
    """Czeka, aż okno główne będzie gotowe, i instaluje wstążkę."""
    mw = Gui.getMainWindow()
    if mw is not None and mw.isVisible() and Gui.activeWorkbench() is not None:
        try:
            from . import cadribbon_commands
            cadribbon_commands.register()
            install()
        except Exception:
            import traceback
            App.Console.PrintError("CadRibbon: błąd instalacji\n%s\n" % traceback.format_exc())
        return
    if attempt < 150:
        QtCore.QTimer.singleShot(200, partial(boot, attempt + 1))
