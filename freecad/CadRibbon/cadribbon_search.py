# -*- coding: utf-8 -*-
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
"""Wyszukiwarka komend (klawisz U, przycisk na wstążce i w okrągłym menu): wpisz nazwę, Enter uruchamia.

Przeszukuje komendy wstążki (polskie nazwy, własne ikony) i wszystkie zarejestrowane
komendy FreeCAD; dopasowuje też nazwy angielskie, identyfikatory i tekst bez polskich znaków.
"""

import unicodedata

import FreeCAD as App
import FreeCADGui as Gui

from .cadribbon_i18n import tr
from PySide import QtCore, QtGui, QtWidgets

PARAM = "User parameter:BaseApp/Preferences/Mod/CadRibbon"
MAX_RESULTS = 40
MAX_RECENT = 8
SKIP = {"Std_Workbench", "Std_DlgMacroExecuteDirect", "Std_WhatsThis"}

_popup = None


def normalize(text):
    text = text.replace("&", "").replace("ł", "l").replace("Ł", "L").lower()
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


def recent():
    return [c for c in App.ParamGet(PARAM).GetString("RecentCommands", "").split(";") if c]


def remember(command):
    items = [command] + [c for c in recent() if c != command]
    App.ParamGet(PARAM).SetString("RecentCommands", ";".join(items[:MAX_RECENT]))


def build_index():
    from . import cadribbon_ui as R
    layout = R.load_layout()
    entries, seen = [], set()

    def add(label, command, icon, where, extra=()):
        if command in seen or not label:
            return
        seen.add(command)
        texts = [normalize(label)] + [normalize(t) for t in extra if t]
        entries.append({"label": label, "command": command, "icon": icon, "where": where,
                        "texts": texts, "ribbon": where.startswith(tr("Wstążka"))})

    for tab in layout["tabs"]:
        for group in tab["groups"]:
            for key in group["items"]:
                spec = layout["commands"][key]
                base = R.split_command(spec["command"])[0]
                extra = [base]
                cmd = Gui.Command.get(base)
                if cmd is not None and "#" not in spec["command"]:
                    try:
                        extra.append(cmd.getInfo().get("menuText", ""))
                    except Exception:
                        pass
                add(tr(spec["label"]), spec["command"], R.command_icon(spec),
                    tr("Wstążka › %s › %s") % (tr(tab["label"]).capitalize(), tr(group["label"]).capitalize()), extra)

    for base in sorted(Gui.Command.listAll()):
        if base in SKIP or base.startswith("CadRibbon_"):
            continue
        cmd = Gui.Command.get(base)
        if cmd is None:
            continue
        try:
            info = cmd.getInfo()
            actions = [a for a in (cmd.getAction() or []) if a is not None and not a.isSeparator()]
        except Exception:
            continue
        where = base.split("_")[0]
        if len(actions) > 1:  # komenda grupowa: każdy wariant osobno
            for i, act in enumerate(actions):
                add(act.text().replace("&", ""), "%s#%d" % (base, i), act.icon(), where, [base])
        else:
            label = actions[0].text().replace("&", "") if actions else info.get("menuText", "")
            add(label, base, actions[0].icon() if actions else QtGui.QIcon(), where,
                [base, info.get("menuText", "")])
    return entries


def rank(entries, query):
    words = normalize(query).split()
    recent_list = recent()
    if not words:  # bez zapytania: ostatnio używane
        by_command = {e["command"]: e for e in entries}
        return [by_command[c] for c in recent_list if c in by_command]
    scored = []
    for e in entries:
        total = 0
        for w in words:
            best = None
            for i, t in enumerate(e["texts"]):
                main = i == 0
                # początek nazwy/słowa (także angielskiej) przed fragmentem ze środka słowa
                if t.startswith(w):
                    s = 0 if main else 2
                elif any(part.startswith(w) for part in t.replace("_", " ").split()):
                    s = 1 if main else 3
                elif w in t:
                    s = 4 if main else 5
                else:
                    continue
                best = s if best is None else min(best, s)
            if best is None:
                break
            total += best
        else:
            bonus = (2 if e["ribbon"] else 0) + (3 if e["command"] in recent_list else 0)
            scored.append((total * 10 - bonus, e["label"], e))
    scored.sort(key=lambda t: (t[0], t[1]))
    return [e for _, _, e in scored[:MAX_RESULTS]]


class CommandSearch(QtWidgets.QFrame):
    def __init__(self, mw):
        super().__init__(mw, QtCore.Qt.Popup | QtCore.Qt.FramelessWindowHint)
        self.setObjectName("CadRibbonSearch")
        self.entries = []
        box = QtWidgets.QVBoxLayout(self)
        box.setContentsMargins(10, 10, 10, 8)
        box.setSpacing(6)
        self.edit = QtWidgets.QLineEdit(self)
        self.edit.setPlaceholderText(tr("Szukaj komendy… (np. walec, otwór, pad)"))
        self.edit.setClearButtonEnabled(True)
        self.edit.textChanged.connect(self.refresh)
        self.edit.installEventFilter(self)
        box.addWidget(self.edit)
        self.list = QtWidgets.QTreeWidget(self)
        self.list.setColumnCount(3)
        self.list.setHeaderHidden(True)
        self.list.setRootIsDecorated(False)
        self.list.setUniformRowHeights(True)
        from . import cadribbon_ui as R
        size = R.menu_icon_size()
        self.list.setIconSize(QtCore.QSize(size, size))
        self.list.setFocusPolicy(QtCore.Qt.NoFocus)
        self.list.itemActivated.connect(lambda item, col: self.run(item))
        self.list.itemClicked.connect(lambda item, col: self.run(item))
        header = self.list.header()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QtWidgets.QHeaderView.Stretch)
        header.setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QtWidgets.QHeaderView.ResizeToContents)
        box.addWidget(self.list)
        hint = QtWidgets.QLabel(tr("↑ ↓ wybór   ·   Enter uruchom   ·   Esc zamknij"), self)
        hint.setStyleSheet("color: gray; font-size: 8pt;")
        box.addWidget(hint)
        self.resize(620, 460)
        self.apply_style()

    def apply_style(self):
        from . import cadribbon_ui as R
        dark = R.is_dark()
        bg, border = ("#2f353d", "#4a525c") if dark else ("#ffffff", "#c9d2dc")
        accent = "#5ea6f5" if dark else "#1f6fd1"
        self.setStyleSheet(
            "#CadRibbonSearch { background: %s; border: 1px solid %s; border-radius: 10px; }"
            "#CadRibbonSearch QLineEdit { padding: 6px 8px; border: 1px solid %s; border-radius: 6px;"
            " font-size: 11pt; }"
            "#CadRibbonSearch QLineEdit:focus { border-color: %s; }"
            "#CadRibbonSearch QTreeWidget { border: none; background: transparent; }"
            "#CadRibbonSearch QTreeWidget::item { padding: 3px 2px; }" % (bg, border, border, accent))

    # ---- dane ----------------------------------------------------------------
    def open(self):
        self.entries = build_index()
        self.edit.blockSignals(True)
        self.edit.clear()
        self.edit.blockSignals(False)
        self.refresh()
        mw = self.parentWidget()
        area = mw.centralWidget() or mw
        top_left = area.mapToGlobal(QtCore.QPoint((area.width() - self.width()) // 2, 40))
        self.move(top_left)
        self.show()
        self.raise_()
        self.activateWindow()
        self.edit.setFocus()

    def refresh(self, *_):
        from . import cadribbon_keys
        from . import cadribbon_ui as R
        self.list.clear()
        gray = QtGui.QBrush(QtGui.QColor(128, 128, 128))
        for e in rank(self.entries, self.edit.text()):
            active, shortcut = R.command_state(e["command"])
            key = cadribbon_keys.key_for(e["command"]) or shortcut
            item = QtWidgets.QTreeWidgetItem([e["label"], e["where"], key])
            item.setIcon(0, e["icon"])
            item.setData(0, QtCore.Qt.UserRole, e["command"])
            item.setToolTip(0, e["command"])
            for col in (1, 2):
                item.setForeground(col, gray)
            if not active:
                item.setForeground(0, gray)
                item.setToolTip(0, tr("%s – teraz niedostępna") % e["command"])
            self.list.addTopLevelItem(item)
        if self.list.topLevelItemCount():
            self.list.setCurrentItem(self.list.topLevelItem(0))

    # ---- klawiatura i uruchamianie --------------------------------------------
    def eventFilter(self, obj, ev):
        if obj is self.edit and ev.type() == QtCore.QEvent.KeyPress:
            key = ev.key()
            if key in (QtCore.Qt.Key_Down, QtCore.Qt.Key_Up):
                row = self.list.indexOfTopLevelItem(self.list.currentItem())
                row += 1 if key == QtCore.Qt.Key_Down else -1
                if 0 <= row < self.list.topLevelItemCount():
                    self.list.setCurrentItem(self.list.topLevelItem(row))
                return True
            if key in (QtCore.Qt.Key_Return, QtCore.Qt.Key_Enter):
                self.run(self.list.currentItem())
                return True
        return False

    def run(self, item):
        if item is None:
            return
        command = item.data(0, QtCore.Qt.UserRole)
        self.hide()
        remember(command)

        def go():
            from . import cadribbon_ui as R
            active, _ = R.command_state(command)
            if not active:
                Gui.getMainWindow().statusBar().showMessage(
                    tr("„%s” jest teraz niedostępna (np. wymaga zaznaczenia)") % item.text(0), 5000)
            R.run_command(command)

        QtCore.QTimer.singleShot(0, go)


def open_search():
    global _popup
    if _popup is None:
        _popup = CommandSearch(Gui.getMainWindow())
    _popup.open()
    return _popup
