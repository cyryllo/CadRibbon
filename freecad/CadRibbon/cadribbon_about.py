# -*- coding: utf-8 -*-
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
"""Okno „CadRibbon”: o dodatku, ściąga skrótów i ustawienia wstążki."""

import copy
import json
import os
import re

import FreeCAD as App
import FreeCADGui as Gui

from .cadribbon_i18n import english, tr
from PySide import QtCore, QtWidgets

from . import cadribbon_keys as K
from . import cadribbon_ui as R
_dialog = None

TABS = (tr("O dodatku"), tr("Skróty"), tr("Ustawienia"), tr("Układ wstążki"))

ABOUT_HTML = """
<h2 style="margin-bottom:2px">CadRibbon</h2>
<p style="color:gray; margin-top:0">Wstążka w stylu Fusion 360 dla FreeCAD &nbsp;·&nbsp; wersja %(version)s</p>

<h3>Po co powstał</h3>
<p>Żeby w FreeCAD pracowało się tak jak w Fusion 360: komendy zebrane w zakładki i grupy zamiast
kilkunastu pasków narzędzi, modelowanie bez ciągłego przełączania workbenchy i znajome skróty
klawiszowe. Ma ułatwić przesiadkę z Fusion 360 i przyspieszyć codzienne modelowanie.</p>

<h3>Co oferuje</h3>
<ul>
<li><b>Wstążka</b> z zakładkami BRYŁA · SZKIC · POWIERZCHNIA · NARZĘDZIA i grupami (Utwórz, Modyfikuj,
Konstrukcja, Złóż, Zbadaj, Wstaw) – pełna lista pod nazwą grupy, własne czytelne ikony.</li>
<li><b>Komponenty</b> jak w Fusion: „Nowy komponent” zakłada Część z bryłą; bryły proste
i elementy pomocnicze nie wymagają wcześniejszego tworzenia bryły.</li>
<li><b>Szkic bez okna z listą</b>: płaszczyzny XY/XZ/YZ w widoku 3D albo klik w płaską ścianę
dowolnego komponentu.</li>
<li><b>Wyszukiwarka komend</b> pod klawiszem <b>U</b> (oraz przycisk na wstążce i w okrągłym menu) oraz <b>skróty jednoklawiszowe</b> jak w Fusion –
tylko te, które nie kolidują ze skrótami FreeCAD (zakładka „Skróty”).</li>
<li><b>Okrągłe menu pod prawym przyciskiem</b> w widoku 3D: komendy zależne od tego, co jest pod kursorem
(płaska lub zakrzywiona ściana, krawędź, narożnik, płaszczyzna, oś, punkt, szkic, bryła albo puste miejsce;
np. przy narożniku: zaokrąglij lub sfazuj narożnik), „Powtórz” ostatnią, a pod okręgiem lista: Szukaj komendy,
Ukryj zaznaczone, Izoluj (i Zakończ izolację), Dopasuj widok, Menu FreeCAD…. W szkicu, gdy żadne narzędzie
nie jest aktywne: linia, prostokąt, okrąg, łuk, przytnij, wymiar, wiązania i Zakończ szkic; podczas rysowania
prawy przycisk kończy narzędzie jak dotąd. Przeciąganie prawym przyciskiem obraca widok jak dotąd.</li>
<li><b>Zakładki innych workbenchy</b> (CAM, Draft, FEM, TechDraw…) budowane z ich pasków narzędzi;
CAM, złożenia, TechDraw, Draft i FEM z ikonami w stylu dodatku.</li>
<li><b>Własny układ wstążki</b> bez programowania: zakładka „Układ wstążki” w tym oknie.</li>
<li><b>Okno zadań w stylu Fusion</b>: ikona i krótka nazwa operacji w nagłówku (np. WYCIĄGNIĘCIE),
nasze ikony sekcji, OK i Anuluj na dole po prawej, zaraz pod parametrami.</li>
<li><b>Oś czasu</b> na dole okna: historia całego projektu (wszystkie bryły, każda w swoim kolorze). Przeciągnij znacznik (albo ⏮ ◀ ▶ ⏭), żeby cofnąć
model do wcześniejszego kroku – nowa operacja trafi wtedy w to miejsce historii. Klik zaznacza, dwuklik edytuje,
prawy klik: przesuń znacznik, wyłącz operację, zmień nazwę, usuń. Czerwona kreska = operacja z błędem.</li>
<li><b>Ostrzeżenie o uszkodzonym kształcie</b>: gdy operacja (np. skorupa na bryle z zaokrągleniami) da zepsutą
bryłę, nad OK pojawia się czerwony komunikat z podpowiedzią; po zatwierdzeniu – także nad widokiem 3D.</li>
<li>Szybki dostęp (Start, Nowy, Otwórz, Zapisz, Cofnij, Ponów), jasny i ciemny motyw.</li>
</ul>

<h3>Czego nie zmienia</h3>
<p>Każdy przycisk wywołuje zwykłą komendę FreeCAD – pliki i modele są w pełni zgodne z FreeCAD bez
dodatku. Twoje skróty klawiszowe i układ pasków w ustawieniach FreeCAD zostają nietknięte: po
wyłączeniu dodatku FreeCAD wygląda tak jak wcześniej.</p>

<h3>Jak wyłączyć lub odinstalować</h3>
<p>Poszczególne funkcje wyłączysz w zakładce „Ustawienia” (lub prawym klikiem na wstążce).
Aby odinstalować dodatek, usuń folder (albo link)<br><code>%(path)s</code><br>i uruchom FreeCAD
ponownie.</p>
"""

ABOUT_HTML_EN = """
<h2 style="margin-bottom:2px">CadRibbon</h2>
<p style="color:gray; margin-top:0">A ribbon interface for FreeCAD &nbsp;·&nbsp; version %(version)s</p>

<h3>Why</h3>
<p>To make FreeCAD feel like a modern parametric CAD tool: commands gathered in tabs and groups instead of a
dozen toolbars, modelling without constant workbench switching, and familiar single-key shortcuts. It makes
switching from commercial CAD tools easier and speeds up everyday modelling.</p>

<h3>What it offers</h3>
<ul>
<li><b>Ribbon</b> with SOLID · SKETCH · SURFACE · TOOLS tabs and groups (Create, Modify, Construct, Assemble,
Inspect, Insert) – the full list opens under the group name; clear, consistent icons.</li>
<li><b>Components</b>: “New component” creates a Part with a body inside; primitives and datum features do
not need a body created first.</li>
<li><b>Sketch without a dialog</b>: XY/XZ/YZ planes appear in the 3D view, or click a planar face of any
component.</li>
<li><b>Command search</b> on the <b>U</b> key (also a ribbon button and the radial menu) and <b>single-key shortcuts</b> – only keys that do not
clash with FreeCAD's own shortcuts (see the “Shortcuts” tab).</li>
<li><b>Radial menu on the right mouse button</b> in the 3D view: commands for whatever is under the cursor
(planar or curved face, edge, corner, plane, axis, point, sketch, body or empty space; e.g. on a corner:
fillet or chamfer the corner), “Repeat” the last command, and a list below the circle: Search commands,
Hide selected, Isolate (and End isolation), Fit view, FreeCAD menu…. In a sketch, when no tool is active:
line, rectangle, circle, arc, trim, dimension, constraints and Finish sketch; while drawing, the right button
ends the tool as before. Right-dragging still rotates the view.</li>
<li><b>Tabs for other workbenches</b> (CAM, Draft, FEM, TechDraw…) built from their toolbars; CAM, Assembly,
TechDraw, Draft and FEM use the add-on's icons.</li>
<li><b>Your own ribbon layout</b> without programming: the “Ribbon layout” tab in this window.</li>
<li><b>Cleaner task panel</b>: operation icon and short name in the header (e.g. EXTRUDE), section icons, OK and
Cancel at the bottom right, right below the parameters.</li>
<li><b>Timeline</b> at the bottom of the window: the history of the whole project (all bodies, each in its own colour). Drag the marker (or ⏮ ◀ ▶ ⏭) to roll
the model back – a new feature is then inserted at that point. Click selects, double-click edits, right-click:
move marker, suppress, rename, delete. A red bar marks a feature with an error.</li>
<li><b>Invalid shape warning</b>: when an operation (e.g. a shell on a filleted body) produces a broken solid, a red
message with a hint appears above OK; after confirming, also above the 3D view.</li>
<li>Quick access (Start, New, Open, Save, Undo, Redo), light and dark theme.</li>
</ul>

<h3>What it does not change</h3>
<p>Every button runs a regular FreeCAD command – files and models stay fully compatible with FreeCAD without the
add-on. Your keyboard shortcuts and toolbar setup in FreeCAD's settings are left untouched: with the add-on
disabled, FreeCAD looks as before.</p>

<h3>How to disable or uninstall</h3>
<p>Turn individual features off in the “Settings” tab (or with a right click on the ribbon).
To uninstall, use the Addon Manager or remove the folder<br><code>%(path)s</code><br>and restart FreeCAD.</p>
"""


def _labels():
    """Komenda -> polska nazwa z układu wstążki (albo nazwa z FreeCAD)."""
    out = {}
    for spec in R.load_layout()["commands"].values():
        out.setdefault(spec["command"], tr(spec["label"]))
    out[K.SEARCH] = tr("Wyszukiwarka komend")
    return out


# Co FreeCAD 26.3 ma na tych samych klawiszach (spisane z FreeCAD 26.3). Skróty dodatku nie zastępują żadnego
# skrótu FreeCAD – D w szkicu to ta sama komenda; poza szkicem w Part Design pojedyncze litery są wolne.
OVERRIDDEN = {
    "sketch": {"D": tr("Wymiar (to samo)")},
    "model": {},
}


def _key_table(keys, overridden_map, labels):
    table = QtWidgets.QTableWidget(len(keys), 3)
    table.setHorizontalHeaderLabels([tr("Klawisz"), tr("Komenda"), tr("Skrót FreeCAD na tym klawiszu")])
    table.verticalHeader().setVisible(False)
    table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
    table.setSelectionMode(QtWidgets.QAbstractItemView.NoSelection)
    table.setFocusPolicy(QtCore.Qt.NoFocus)
    for row, (key, action) in enumerate(sorted(keys.items(), key=lambda kv: (kv[0] != "S", kv[0]))):
        overridden = overridden_map.get(key, "")
        items = [QtWidgets.QTableWidgetItem(key), QtWidgets.QTableWidgetItem(labels.get(action, action)),
                 QtWidgets.QTableWidgetItem(overridden or "–")]
        items[0].setTextAlignment(QtCore.Qt.AlignCenter)
        font = items[0].font()
        font.setBold(True)
        items[0].setFont(font)
        for col, item in enumerate(items):
            table.setItem(row, col, item)
    header = table.horizontalHeader()
    header.setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeToContents)
    header.setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeToContents)
    header.setSectionResizeMode(2, QtWidgets.QHeaderView.Stretch)
    table.setMinimumHeight(table.verticalHeader().length() + header.height() + 4)
    return table


class AboutDialog(QtWidgets.QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setObjectName("CadRibbonAboutDialog")
        self.setWindowTitle(tr("CadRibbon – ustawienia, skróty i informacje"))
        self.resize(760, 640)
        box = QtWidgets.QVBoxLayout(self)
        self.tabs = QtWidgets.QTabWidget(self)
        box.addWidget(self.tabs)
        self.tabs.addTab(self._about_tab(), TABS[0])
        self.tabs.addTab(self._keys_tab(), TABS[1])
        self.tabs.addTab(self._settings_tab(), TABS[2])
        self.layout_editor = LayoutEditor(self)
        self.tabs.addTab(self.layout_editor, TABS[3])
        buttons = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Close, self)
        buttons.rejected.connect(self.close)
        box.addWidget(buttons)

    # ---- O dodatku ----------------------------------------------------------
    def _about_tab(self):
        path = os.path.join(App.getUserAppDataDir(), "Mod", "CadRibbon")
        text = QtWidgets.QTextBrowser()
        text.setObjectName("CadRibbonAboutText")
        text.setOpenExternalLinks(True)
        text.setHtml((ABOUT_HTML_EN if english() else ABOUT_HTML) % {"version": R.CADRIBBON_VERSION, "path": path})
        return text

    # ---- Skróty ---------------------------------------------------------------
    def _keys_tab(self):
        labels = _labels()
        page = QtWidgets.QWidget()
        box = QtWidgets.QVBoxLayout(page)
        self.keys_check = QtWidgets.QCheckBox(tr("Skróty jak w Fusion włączone"))
        self.keys_check.setChecked(R.option_checked("keys"))
        self.keys_check.toggled.connect(lambda on: self._set("keys", on))
        box.addWidget(self.keys_check)
        info = QtWidgets.QLabel(
            tr("Tylko klawisze, których nie używa FreeCAD – jego skróty (np. w szkicu C zbieżność, L wymiar, "
            "G, L linia) działają jak zwykle. Skróty działają w oknie głównym, ale nie podczas wpisywania "
            "tekstu w pola (np. wymiarów)."))
        info.setWordWrap(True)
        info.setStyleSheet("color: gray;")
        box.addWidget(info)
        sections = (
            (tr("W szkicu"), K.SKETCH_KEYS, OVERRIDDEN["sketch"]),
            (tr("Poza szkicem – Part Design"), K.MODEL_KEYS, OVERRIDDEN["model"]),
            (tr("Pozostałe workbenche (CAM, Draft…)"), K.OTHER_KEYS, {}),
        )
        for title, keys, overridden in sections:
            label = QtWidgets.QLabel("<b>%s</b>" % title)
            box.addWidget(label)
            box.addWidget(_key_table(keys, overridden, labels))
        box.addStretch(1)
        scroll = QtWidgets.QScrollArea()
        scroll.setWidget(page)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QtWidgets.QFrame.NoFrame)
        return scroll

    # ---- Ustawienia ------------------------------------------------------------
    def _settings_tab(self):
        page = QtWidgets.QWidget()
        box = QtWidgets.QVBoxLayout(page)
        self.option_boxes = {}
        for key, label, *_ in R.OPTIONS:
            cb = QtWidgets.QCheckBox(label)
            cb.setChecked(R.option_checked(key))
            cb.toggled.connect(lambda on, k=key: self._set(k, on))
            box.addWidget(cb)
            self.option_boxes[key] = cb
        row = QtWidgets.QHBoxLayout()
        row.addWidget(QtWidgets.QLabel(tr("Rozmiar ikon:")))
        self.size_combo = QtWidgets.QComboBox()
        current = R.params().GetInt(R.ICON_SIZE_PARAM, R.DEFAULT_ICON_SIZE)
        for text, size in R.ICON_SIZES:
            self.size_combo.addItem("%s (%d px)" % (text, size), size)
            if size == current:
                self.size_combo.setCurrentIndex(self.size_combo.count() - 1)
        self.size_combo.currentIndexChanged.connect(
            lambda i: R._ribbon and R._ribbon.set_icon_size(self.size_combo.itemData(i)))
        row.addWidget(self.size_combo)
        row.addStretch(1)
        box.addLayout(row)
        note = QtWidgets.QLabel(tr("Zmiany działają od razu. Ustawienia są zapisywane w konfiguracji FreeCAD "
                                "(Mod/CadRibbon)."))
        note.setWordWrap(True)
        note.setStyleSheet("color: gray;")
        box.addWidget(note)
        box.addStretch(1)
        return page

    def _set(self, key, on):
        if R._ribbon is not None:
            R._ribbon.set_option(key, on)
        self.refresh_state()

    def refresh_state(self):
        """Przełączniki zgodne z aktualnymi ustawieniami (mogły się zmienić z menu wstążki)."""
        boxes = [(self.keys_check, "keys")] + [(cb, k) for k, cb in self.option_boxes.items()]
        for cb, key in boxes:
            if cb.isChecked() != R.option_checked(key):
                cb.blockSignals(True)
                cb.setChecked(R.option_checked(key))
                cb.blockSignals(False)
        size = R.params().GetInt(R.ICON_SIZE_PARAM, R.DEFAULT_ICON_SIZE)
        index = self.size_combo.findData(size)
        if index >= 0 and index != self.size_combo.currentIndex():
            self.size_combo.blockSignals(True)
            self.size_combo.setCurrentIndex(index)
            self.size_combo.blockSignals(False)


# --------------------------------------------------------------------------- #
# Edytor układu wstążki
# --------------------------------------------------------------------------- #
class CommandPicker(QtWidgets.QDialog):
    """Wybór komendy do dodania: wyszukiwanie jak w wyszukiwarce komend."""

    def __init__(self, parent):
        super().__init__(parent)
        from . import cadribbon_search as SR
        self.SR = SR
        self.setWindowTitle(tr("Dodaj komendę do wstążki"))
        self.resize(560, 480)
        box = QtWidgets.QVBoxLayout(self)
        self.edit = QtWidgets.QLineEdit(self)
        self.edit.setPlaceholderText(tr("Szukaj komendy… (np. otwór, linia, pomiar, TechDraw)"))
        box.addWidget(self.edit)
        self.list = QtWidgets.QListWidget(self)
        size = R.menu_icon_size()
        self.list.setIconSize(QtCore.QSize(size, size))
        box.addWidget(self.list)
        buttons = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel, self)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        box.addWidget(buttons)
        self.entries = SR.build_index()
        self.edit.textChanged.connect(self.refresh)
        self.list.itemDoubleClicked.connect(lambda *_: self.accept())
        self.refresh()

    def refresh(self, *_):
        self.list.clear()
        found = self.SR.rank(self.entries, self.edit.text()) if self.edit.text().strip() else self.entries[:40]
        for e in found:
            item = QtWidgets.QListWidgetItem(e["icon"], "%s    —  %s" % (e["label"], e["where"]))
            item.setData(QtCore.Qt.UserRole, e)
            self.list.addItem(item)
        if self.list.count():
            self.list.setCurrentRow(0)

    def chosen(self):
        item = self.list.currentItem()
        return item.data(QtCore.Qt.UserRole) if item else None


def _workbench_icon_file(command):
    try:
        with open(os.path.join(R.HERE, "workbench_icons.json"), encoding="utf-8") as f:
            mapping = json.load(f)
    except Exception:
        return None
    base, index = R.split_command(command)
    return mapping.get("%s#%d" % (base, index)) or (mapping.get(base) if index == 0 else None)


class LayoutEditor(QtWidgets.QWidget):
    """Zakładki -> grupy -> komendy; zmiany zapisywane od razu do układu użytkownika."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout_data = copy.deepcopy(R.load_layout())
        row = QtWidgets.QHBoxLayout(self)
        left = QtWidgets.QVBoxLayout()
        info = QtWidgets.QLabel(tr("Dwuklik na grupie zmienia nazwę. „Na wstążce” – komenda ma przycisk na wstążce; "
                                "pozostałe są tylko w liście pod nazwą grupy. Zmiany działają od razu."))
        info.setWordWrap(True)
        info.setStyleSheet("color: gray;")
        left.addWidget(info)
        self.tree = QtWidgets.QTreeWidget(self)
        self.tree.setHeaderLabels([tr("Element"), tr("Na wstążce")])
        self.tree.setIconSize(QtCore.QSize(R.menu_icon_size(), R.menu_icon_size()))
        self.tree.header().setSectionResizeMode(0, QtWidgets.QHeaderView.Stretch)
        self.tree.header().setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeToContents)
        self.tree.itemChanged.connect(self.on_item_changed)
        left.addWidget(self.tree)
        row.addLayout(left, 1)
        buttons = QtWidgets.QVBoxLayout()
        self.actions = {}
        for key, text in (("add", tr("Dodaj komendę…")), ("remove", tr("Usuń")), ("up", tr("W górę")), ("down", tr("W dół")),
                          ("primary", tr("Na wstążce / tylko w liście")), ("group", tr("Nowa grupa")),
                          (None, None), ("reset", tr("Przywróć domyślny układ"))):
            if key is None:
                buttons.addSpacing(16)
                continue
            b = QtWidgets.QPushButton(text, self)
            b.clicked.connect(getattr(self, "do_" + key))
            buttons.addWidget(b)
            self.actions[key] = b
        buttons.addStretch(1)
        row.addLayout(buttons)
        self.populate()

    # ---- drzewo -----------------------------------------------------------------
    def populate(self, select=None):
        self.tree.blockSignals(True)
        self.tree.clear()
        commands = self.layout_data["commands"]
        bold = None
        for ti, tab in enumerate(self.layout_data["tabs"]):
            t_item = QtWidgets.QTreeWidgetItem([tr(tab["label"]), ""])
            t_item.setData(0, QtCore.Qt.UserRole, ("tab", ti))
            self.tree.addTopLevelItem(t_item)
            for gi, group in enumerate(tab["groups"]):
                g_item = QtWidgets.QTreeWidgetItem([tr(group["label"]), ""])
                g_item.setData(0, QtCore.Qt.UserRole, ("group", ti, gi))
                g_item.setFlags(g_item.flags() | QtCore.Qt.ItemIsEditable)
                t_item.addChild(g_item)
                for key in group["items"]:
                    spec = commands.get(key)
                    if spec is None:
                        continue
                    on = key in group["primary"]
                    c_item = QtWidgets.QTreeWidgetItem([tr(spec["label"]), "✓" if on else ""])
                    c_item.setIcon(0, R.command_icon(spec))
                    c_item.setData(0, QtCore.Qt.UserRole, ("cmd", ti, gi, key))
                    c_item.setToolTip(0, spec["command"])
                    if on:
                        if bold is None:
                            bold = c_item.font(0)
                            bold.setBold(True)
                        c_item.setFont(0, bold)
                    g_item.addChild(c_item)
            t_item.setExpanded(True)
        self.tree.blockSignals(False)
        if select is not None:
            self._select(select)

    def _select(self, ref):
        it = QtWidgets.QTreeWidgetItemIterator(self.tree)
        while it.value():
            item = it.value()
            if item.data(0, QtCore.Qt.UserRole) == ref:
                self.tree.setCurrentItem(item)
                item.parent() and item.parent().setExpanded(True)
                return
            it += 1

    def current(self):
        item = self.tree.currentItem()
        return item.data(0, QtCore.Qt.UserRole) if item else None

    # ---- zapis ----------------------------------------------------------------
    def apply(self, select=None):
        for tab in self.layout_data["tabs"]:
            for g in tab["groups"]:
                g["primary"] = [k for k in g["items"] if k in set(g["primary"])]
        R.save_user_layout(self.layout_data)
        if R._ribbon is not None:
            R._ribbon.reload_layout()
        self.populate(select)

    def _group(self, ref):
        if ref and ref[0] in ("group", "cmd"):
            return self.layout_data["tabs"][ref[1]]["groups"][ref[2]]
        return None

    # ---- akcje ---------------------------------------------------------------
    def do_add(self):
        ref = self.current()
        group = self._group(ref)
        if group is None:
            QtWidgets.QMessageBox.information(self, tr("Dodaj komendę"), tr("Najpierw zaznacz grupę albo komendę w grupie."))
            return
        picker = CommandPicker(self)
        if picker.exec() != QtWidgets.QDialog.Accepted or picker.chosen() is None:
            return
        self.add_command(ref, picker.chosen())

    def add_command(self, ref, entry):
        """Dodaje komendę (wpis z wyszukiwarki) do grupy z ref; widoczną na wstążce."""
        group = self._group(ref)
        commands = self.layout_data["commands"]
        key = next((k for k, spec in commands.items() if spec["command"] == entry["command"]), None)
        if key is None:
            key = "user_" + re.sub(r"[^A-Za-z0-9]+", "_", entry["command"])
            commands[key] = {"label": entry["label"], "command": entry["command"],
                             "icon": _workbench_icon_file(entry["command"])}
        if key not in group["items"]:
            group["items"].append(key)
        if key not in group["primary"]:
            group["primary"].append(key)
        self.apply(("cmd", ref[1], ref[2], key))

    def do_remove(self):
        ref = self.current()
        if not ref:
            return
        if ref[0] == "cmd":
            group = self._group(ref)
            group["items"] = [k for k in group["items"] if k != ref[3]]
            group["primary"] = [k for k in group["primary"] if k != ref[3]]
            self.apply(("group", ref[1], ref[2]))
        elif ref[0] == "group":
            groups = self.layout_data["tabs"][ref[1]]["groups"]
            if groups[ref[2]]["items"]:
                QtWidgets.QMessageBox.information(self, tr("Usuń grupę"), tr("Grupa nie jest pusta – najpierw usuń jej komendy."))
                return
            del groups[ref[2]]
            self.apply(("tab", ref[1]))

    def _move(self, delta):
        ref = self.current()
        if not ref:
            return
        if ref[0] == "cmd":
            items = self._group(ref)["items"]
            i = items.index(ref[3])
            j = i + delta
            if 0 <= j < len(items):
                items[i], items[j] = items[j], items[i]
                self.apply(ref)
        elif ref[0] == "group":
            groups = self.layout_data["tabs"][ref[1]]["groups"]
            i, j = ref[2], ref[2] + delta
            if 0 <= j < len(groups):
                groups[i], groups[j] = groups[j], groups[i]
                self.apply(("group", ref[1], j))

    def do_up(self):
        self._move(-1)

    def do_down(self):
        self._move(1)

    def do_primary(self):
        ref = self.current()
        if not ref or ref[0] != "cmd":
            return
        group = self._group(ref)
        if ref[3] in group["primary"]:
            group["primary"].remove(ref[3])
        else:
            group["primary"].append(ref[3])
        self.apply(ref)

    def do_group(self):
        ref = self.current()
        if not ref:
            return
        groups = self.layout_data["tabs"][ref[1]]["groups"]
        groups.append({"label": "NOWA GRUPA", "primary": [], "items": []})
        self.apply(("group", ref[1], len(groups) - 1))

    def on_item_changed(self, item, column):
        ref = item.data(0, QtCore.Qt.UserRole)
        if ref and ref[0] == "group" and column == 0:
            text = item.text(0).strip().upper()
            if text:
                self.layout_data["tabs"][ref[1]]["groups"][ref[2]]["label"] = text
                self.apply(ref)

    def do_reset(self):
        R.reset_user_layout()
        self.layout_data = copy.deepcopy(R.default_layout())
        if R._ribbon is not None:
            R._ribbon.reload_layout()
        self.populate()


def open_dialog(tab=0):
    global _dialog
    if _dialog is None:
        _dialog = AboutDialog(Gui.getMainWindow())
    _dialog.refresh_state()
    _dialog.tabs.setCurrentIndex(tab)
    _dialog.show()
    _dialog.raise_()
    _dialog.activateWindow()
    return _dialog
