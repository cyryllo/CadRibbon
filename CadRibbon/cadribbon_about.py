# -*- coding: utf-8 -*-
"""Okno „CadRibbon”: o dodatku, ściąga skrótów i ustawienia wstążki."""

import os

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtWidgets

import cadribbon_keys as K
import cadribbon_ui as R

_dialog = None

TABS = ("O dodatku", "Skróty", "Ustawienia")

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
<li><b>Wyszukiwarka komend</b> pod klawiszem <b>S</b> i <b>skróty Fusion</b> (zakładka „Skróty”).</li>
<li><b>Okrągłe menu pod prawym przyciskiem</b> w widoku 3D (Part Design): najczęstsze komendy, „Powtórz”
ostatnią i dostęp do zwykłego menu FreeCAD. Przeciąganie prawym przyciskiem działa jak dotąd.</li>
<li><b>Zakładki innych workbenchy</b> (CAM, Draft, FEM, TechDraw…) budowane z ich pasków narzędzi.</li>
<li>Szybki dostęp (Start, Nowy, Otwórz, Zapisz, Cofnij, Ponów), odświeżone okno zadań,
jasny i ciemny motyw.</li>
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


def _labels():
    """Komenda -> polska nazwa z układu wstążki (albo nazwa z FreeCAD)."""
    out = {}
    for spec in R.load_layout()["commands"].values():
        out.setdefault(spec["command"], spec["label"])
    out[K.SEARCH] = "Wyszukiwarka komend"
    out[K.FINISH_AND_EXTRUDE] = "Zakończ szkic i wyciągnij"
    return out


# Skróty FreeCAD 26.3 z pojedynczej litery, które zastępują skróty Fusion (spisane z FreeCAD 26.3;
# poza szkicem w Part Design pojedyncze litery są wolne).
OVERRIDDEN = {
    "sketch": {"C": "Zbieżność", "L": "Wymiar poziomy", "T": "Styczność", "P": "Równoległość",
               "S": "Symetria", "E": "Równość", "D": "Wymiar (to samo)"},
    "model": {},
    "other": {"S": "Złącze przesuwne (złożenia)"},
}


def _key_table(keys, overridden_map, labels):
    table = QtWidgets.QTableWidget(len(keys), 3)
    table.setHorizontalHeaderLabels(["Klawisz", "Komenda", "Zastępuje skrót FreeCAD"])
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
        self.setWindowTitle("CadRibbon – ustawienia, skróty i informacje")
        self.resize(760, 640)
        box = QtWidgets.QVBoxLayout(self)
        self.tabs = QtWidgets.QTabWidget(self)
        box.addWidget(self.tabs)
        self.tabs.addTab(self._about_tab(), TABS[0])
        self.tabs.addTab(self._keys_tab(), TABS[1])
        self.tabs.addTab(self._settings_tab(), TABS[2])
        buttons = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Close, self)
        buttons.rejected.connect(self.close)
        box.addWidget(buttons)

    # ---- O dodatku ----------------------------------------------------------
    def _about_tab(self):
        path = os.path.join(App.getUserAppDataDir(), "Mod", "CadRibbon")
        text = QtWidgets.QTextBrowser()
        text.setObjectName("CadRibbonAboutText")
        text.setOpenExternalLinks(True)
        text.setHtml(ABOUT_HTML % {"version": R.CADRIBBON_VERSION, "path": path})
        return text

    # ---- Skróty ---------------------------------------------------------------
    def _keys_tab(self):
        labels = _labels()
        page = QtWidgets.QWidget()
        box = QtWidgets.QVBoxLayout(page)
        self.keys_check = QtWidgets.QCheckBox("Skróty jak w Fusion włączone")
        self.keys_check.setChecked(R.option_checked("keys"))
        self.keys_check.toggled.connect(lambda on: self._set("keys", on))
        box.addWidget(self.keys_check)
        info = QtWidgets.QLabel(
            "Skróty działają w oknie głównym, ale nie podczas wpisywania tekstu w pola (np. wymiarów). "
            "Dwuklawiszowe skróty FreeCAD (np. G, L – linia) działają nadal; H i V w szkicu zostają "
            "z FreeCAD (poziomo, pionowo).")
        info.setWordWrap(True)
        info.setStyleSheet("color: gray;")
        box.addWidget(info)
        sections = (
            ("W szkicu", K.SKETCH_KEYS, OVERRIDDEN["sketch"]),
            ("Poza szkicem – Part Design", K.MODEL_KEYS, OVERRIDDEN["model"]),
            ("Pozostałe workbenche (CAM, Draft…)", K.OTHER_KEYS, OVERRIDDEN["other"]),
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
        row.addWidget(QtWidgets.QLabel("Rozmiar ikon:"))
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
        note = QtWidgets.QLabel("Zmiany działają od razu. Ustawienia są zapisywane w konfiguracji FreeCAD "
                                "(Mod/CadRibbon).")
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
