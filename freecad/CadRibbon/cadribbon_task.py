# -*- coding: utf-8 -*-
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
"""Panel zadań (parametry operacji) w stylu Fusion 360, bez wyjmowania go z doku „Zadania”.

- nagłówek pierwszej sekcji: ikona i krótka nazwa operacji ze wstążki („WYCIĄGNIĘCIE”),
  pozostałe sekcje: nasze ikony (wg klasy sekcji), tytuły wielkimi literami;
- OK i Anuluj na dole, zaraz pod treścią (bez ikon FreeCAD). Obszar przewijany dostaje
  maksymalną wysokość równą treści, więc przy długim panelu przewija się treść, a przyciski zostają.

FreeCAD wstawia przyciski (`TaskEditControl`) na początek układu panelu przy każdym oknie zadań –
przestawiamy je w obrębie tego samego układu (FreeCAD usuwa je stamtąd przy zamknięciu okna).
Wyłączenie opcji „Nowy wygląd okna zadań” przywraca wszystko (`restore`).
"""

import FreeCAD as App
import FreeCADGui as Gui

from .cadribbon_i18n import tr
from PySide import QtCore, QtGui, QtWidgets

try:
    from shiboken6 import isValid
except ImportError:  # pragma: no cover
    def isValid(_obj):
        return True

# typ edytowanego obiektu -> (ikona, nazwa operacji)
OPERATIONS = {
    "PartDesign::Pad": ("pad.svg", tr("Wyciągnięcie")),
    "PartDesign::Pocket": ("pocket.svg", tr("Wycięcie")),
    "PartDesign::Hole": ("hole.svg", tr("Otwór")),
    "PartDesign::Revolution": ("revolve.svg", tr("Obrót")),
    "PartDesign::Groove": ("groove.svg", tr("Rowek obrotowy")),
    "PartDesign::AdditiveLoft": ("loft.svg", tr("Przejście")),
    "PartDesign::SubtractiveLoft": ("loft.svg", tr("Przejście (wycięcie)")),
    "PartDesign::AdditivePipe": ("sweep.svg", tr("Przeciągnięcie")),
    "PartDesign::SubtractivePipe": ("sweep.svg", tr("Przeciągnięcie (wycięcie)")),
    "PartDesign::AdditiveHelix": ("helix.svg", tr("Helisa")),
    "PartDesign::SubtractiveHelix": ("helix.svg", tr("Helisa (wycięcie)")),
    "PartDesign::Fillet": ("fillet.svg", tr("Zaokrąglenie")),
    "PartDesign::Chamfer": ("chamfer.svg", tr("Fazowanie")),
    "PartDesign::Draft": ("draft.svg", tr("Pochylenie")),
    "PartDesign::Thickness": ("shell.svg", tr("Skorupa")),
    "PartDesign::Mirrored": ("mirror.svg", tr("Lustro")),
    "PartDesign::LinearPattern": ("pattern_linear.svg", tr("Szyk liniowy")),
    "PartDesign::PolarPattern": ("pattern_polar.svg", tr("Szyk kołowy")),
    "PartDesign::MultiTransform": ("pattern_linear.svg", tr("Wiele przekształceń")),
    "PartDesign::Boolean": ("boolean.svg", tr("Operacja logiczna")),
    "PartDesign::Plane": ("datum_plane.svg", tr("Płaszczyzna")),
    "PartDesign::Line": ("datum_line.svg", tr("Oś")),
    "PartDesign::Point": ("datum_point.svg", tr("Punkt")),
    "PartDesign::CoordinateSystem": ("local_cs.svg", tr("Układ współrzędnych")),
    "PartDesign::ShapeBinder": ("binder.svg", tr("Łącznik kształtu")),
    "PartDesign::SubShapeBinder": ("binder.svg", tr("Łącznik kształtu")),
    "PartDesign::AdditiveBox": ("box.svg", tr("Prostopadłościan")),
    "PartDesign::SubtractiveBox": ("box.svg", tr("Prostopadłościan (wycięcie)")),
    "PartDesign::AdditiveCylinder": ("cylinder.svg", tr("Walec")),
    "PartDesign::SubtractiveCylinder": ("cylinder.svg", tr("Walec (wycięcie)")),
    "Sketcher::SketchObject": ("sketch.svg", tr("Szkic")),
}
# sekcje inne niż pierwsza: klasa sekcji -> ikona
SECTION_ICONS = {
    "SketcherGui::TaskSketcherConstraints": "c_coincident.svg",
    "SketcherGui::TaskSketcherElements": "sk_line.svg",
    "SketcherGui::TaskSketcherMessages": "sketch.svg",
    "PartDesignGui::TaskFeaturePick": "sketch.svg",
}
HEADER_ICON = 20

_originals = []  # (widżet, tekst, ikona, rozmiar ikony) – do przywrócenia po wyłączeniu opcji
_watched = set()
_pending = False


def enabled():
    return App.ParamGet("User parameter:BaseApp/Preferences/Mod/CadRibbon").GetBool("StyleTaskPanel", True)


def _find_layout(layout, widget):
    if layout is None:
        return None
    if layout.indexOf(widget) >= 0:
        return layout
    for i in range(layout.count()):
        found = _find_layout(layout.itemAt(i).layout(), widget)
        if found is not None:
            return found
    return None


def _parts(tv):
    """(panel, obszar przewijany, przyciski OK/Anuluj, układ z nimi) albo None."""
    # każdy dokument ma własny panel (FreeCAD trzyma je na stosie) – bierzemy widoczny
    panels = [w for w in tv.findChildren(QtWidgets.QWidget) if w.metaObject().className() == "Gui::TaskView::TaskPanel"]
    panel = next((w for w in panels if w.isVisibleTo(tv)), panels[0] if panels else None)
    if panel is None:
        return None
    scroll = next((w for w in panel.findChildren(QtWidgets.QScrollArea) if w.parentWidget() is panel), None)
    control = next((w for w in panel.findChildren(QtWidgets.QWidget)
                    if w.metaObject().className() == "Gui::TaskView::TaskEditControl"), None)
    return panel, scroll, control


def edited_operation():
    gdoc = Gui.ActiveDocument
    vp = gdoc.getInEdit() if gdoc is not None else None
    obj = getattr(vp, "Object", None) if vp is not None else None
    return OPERATIONS.get(obj.TypeId) if obj is not None else None


def sections(tv):
    """Sekcje okna zadań w kolejności: (sekcja, etykieta nagłówka)."""
    result = []
    for header in tv.findChildren(QtWidgets.QWidget):
        if header.metaObject().className() != "QSint::TaskHeader" or not header.isVisibleTo(tv):
            continue
        label = next((w for w in header.findChildren(QtWidgets.QToolButton)
                      if w.metaObject().className() == "QSint::ActionLabel"), None)
        if label is not None:
            result.append((header.parentWidget(), label))
    result.sort(key=lambda s: s[0].mapTo(tv, QtCore.QPoint(0, 0)).y())
    return result


def _remember(widget):
    _originals[:] = [o for o in _originals if isValid(o[0])]
    if not any(w is widget for w, *_ in _originals):
        size = widget.iconSize() if hasattr(widget, "iconSize") else None
        _originals.append((widget, widget.text(), widget.icon(), size))


def _style_headers(tv):
    from . import cadribbon_ui as R
    op = edited_operation()
    for i, (box, label) in enumerate(sections(tv)):
        if label.property("cadribbon_task"):
            continue
        _remember(label)
        icon_file = title = None
        if i == 0 and op is not None:
            icon_file, title = op
        else:
            icon_file = SECTION_ICONS.get(box.metaObject().className())
        if icon_file:
            label.setIcon(R.icon(icon_file))
        label.setIconSize(QtCore.QSize(HEADER_ICON, HEADER_ICON))
        label.setToolTip(label.text())
        label.setText((title or label.text()).upper())
        label.setProperty("cadribbon_task", True)


def _buttons_down(panel, scroll, control):
    layout = _find_layout(panel.layout(), control)
    if layout is None or layout.indexOf(scroll) < 0:
        return
    if layout.indexOf(control) < layout.indexOf(scroll):
        layout.removeWidget(control)
        layout.insertWidget(layout.indexOf(scroll) + 1, control)
    if not any(layout.itemAt(i).spacerItem() is not None for i in range(layout.count())):
        layout.addStretch(1)
    layout.setStretchFactor(scroll, 1000)  # obszar przewijany rośnie do wysokości treści, resztę bierze odstęp
    content = scroll.widget()
    if content is not None:
        height = content.sizeHint().height() + 2 * scroll.frameWidth() + 2
        if scroll.maximumHeight() != height:
            scroll.setMaximumHeight(height)
    box = control.findChild(QtWidgets.QDialogButtonBox)
    if box is not None:
        if box.centerButtons():
            box.setCenterButtons(False)  # jak w Fusion: OK i Anuluj po prawej
            box.setProperty("cadribbon_centered", True)
        for b in box.buttons():
            if not b.icon().isNull():
                _remember(b)
                b.setIcon(QtGui.QIcon())


def _buttons_up(panel, scroll, control):
    layout = _find_layout(panel.layout(), scroll)
    if layout is None:
        return
    for i in reversed(range(layout.count())):
        if layout.itemAt(i).spacerItem() is not None:
            layout.takeAt(i)
    layout.setStretchFactor(scroll, 0)
    scroll.setMaximumHeight(16777215)
    box = control.findChild(QtWidgets.QDialogButtonBox) if control is not None else None
    if box is not None and box.property("cadribbon_centered"):
        box.setCenterButtons(True)
        box.setProperty("cadribbon_centered", None)
    if control is not None and layout.indexOf(control) > layout.indexOf(scroll):
        layout.removeWidget(control)
        layout.insertWidget(layout.indexOf(scroll), control)


class _Watcher(QtCore.QObject):
    """Nowe okno zadań: FreeCAD dokłada przyciski i sekcje – przestawiamy je od razu, bez mignięcia."""

    def eventFilter(self, obj, ev):
        if ev.type() in (QtCore.QEvent.ChildAdded, QtCore.QEvent.LayoutRequest):
            schedule()
        return False


_watcher = None


def schedule():
    global _pending
    if not _pending:
        _pending = True
        QtCore.QTimer.singleShot(0, _run_scheduled)


def _run_scheduled():
    global _pending
    _pending = False
    from . import cadribbon_ui as R
    if R._ribbon is not None:
        update(R._ribbon.task_views())


# --------------------------------------------------------------------------- #
# ostrzeżenie o uszkodzonym kształcie (FreeCAD potrafi po cichu zostawić zepsutą bryłę)
# --------------------------------------------------------------------------- #
HINTS = {
    "PartDesign::Thickness": tr("Skorupa dała uszkodzony kształt. FreeCAD nie radzi sobie ze skorupą do środka na bryle "
                             "z zaokrągleniami: zrób skorupę przed zaokrągleniem, zmniejsz grubość albo skieruj ją "
                             "na zewnątrz (odznacz „Stwórz grubość do wewnątrz”)."),
    "PartDesign::Fillet": tr("Zaokrąglenie dało uszkodzony kształt. Zmniejsz promień: nie może być większy niż ścianka "
                          "ani sąsiednie ściany."),
    "PartDesign::Chamfer": tr("Fazowanie dało uszkodzony kształt. Zmniejsz rozmiar fazy: nie może być większy niż ścianka "
                           "ani sąsiednie ściany."),
}
FAIL_HINTS = {
    "PartDesign::Thickness": tr("Skorupy nie da się policzyć. FreeCAD nie radzi sobie ze skorupą do środka na bryle "
                                "z zaokrągleniami: zrób skorupę przed zaokrągleniem, zmniejsz grubość albo skieruj ją "
                                "na zewnątrz (odznacz „Stwórz grubość do wewnątrz”)."),
    "PartDesign::Fillet": tr("Zaokrąglenia nie da się policzyć. Zmniejsz promień albo wybierz inne krawędzie."),
    "PartDesign::Chamfer": tr("Fazowania nie da się policzyć. Zmniejsz rozmiar fazy albo wybierz inne krawędzie."),
}
GENERIC_FAIL = tr("Operacji nie da się policzyć (szczegóły w widoku raportu). Zmień parametry albo kolejność operacji.")
GENERIC_HINT = tr("Operacja dała uszkodzony kształt (ograniczenie FreeCAD). Zmień parametry albo kolejność operacji.")
NOOP_THICKNESS = (tr("Skorupa nie zmieniła bryły: FreeCAD nie potrafił jej policzyć. Zrób skorupę przed zaokrągleniem "
                  "albo zmień parametry."))

_health = {}  # (dokument, obiekt) -> (hashCode kształtu, komunikat) – sprawdzanie bywa kosztowne
_warn_labels = {}  # id(panelu) -> QLabel (tworzony raz, potem tylko chowany)
_last_edited = None  # (dokument, obiekt) edytowany w otwartym oknie zadań
_banner = None
_banner_token = 0


def shape_problem(obj):
    """Komunikat, jeśli operacja dała uszkodzony kształt (albo skorupa nic nie zmieniła); None, gdy w porządku."""
    try:
        if not obj.isDerivedFrom("PartDesign::Feature"):
            return None
        if "Invalid" in (getattr(obj, "State", []) or []):  # FreeCAD nie przeliczył operacji (błąd w raporcie)
            return FAIL_HINTS.get(obj.TypeId, GENERIC_FAIL)
        shape = obj.Shape
        if shape.isNull():
            return None
        key = (obj.Document.Name, obj.Name)
        stamp = (shape.hashCode(), round(shape.Volume, 6))
        cached = _health.get(key)
        if cached is not None and cached[0] == stamp:
            return cached[1]
        message = None
        if not shape.isValid():
            message = HINTS.get(obj.TypeId, GENERIC_HINT)
        elif obj.TypeId == "PartDesign::Thickness":
            base = getattr(obj, "BaseFeature", None)
            if base is not None and not base.Shape.isNull() and \
                    abs(shape.Volume - base.Shape.Volume) <= 1e-6 * max(1.0, abs(base.Shape.Volume)):
                message = NOOP_THICKNESS
        _health[key] = (stamp, message)
        return message
    except Exception as exc:
        App.Console.PrintLog("CadRibbon: sprawdzanie kształtu: %s\n" % exc)
        return None


def edited_object():
    gdoc = Gui.ActiveDocument
    vp = gdoc.getInEdit() if gdoc is not None else None
    return getattr(vp, "Object", None) if vp is not None else None


class WarningLabel(QtWidgets.QLabel):
    """Czerwony komunikat. Tło malowane ręcznie: w trybie nakładki (Overlay) FreeCAD nie rysuje tła
    zwykłych etykiet z arkusza stylów, więc biały tekst ginąłby na tle modelu."""

    COLOR = QtGui.QColor("#b3261e")

    def paintEvent(self, ev):
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        painter.setPen(QtCore.Qt.NoPen)
        painter.setBrush(self.COLOR)
        painter.drawRoundedRect(QtCore.QRectF(self.rect()), 6, 6)
        painter.end()
        super().paintEvent(ev)


def _warn_label(panel):
    label = _warn_labels.get(id(panel))
    if label is None or not isValid(label):
        label = WarningLabel(panel)
        label.setObjectName("CadRibbonTaskWarning")
        label.setWordWrap(True)
        label.setStyleSheet("#CadRibbonTaskWarning { background: transparent; color: white;"
                            " padding: 7px 10px; font-weight: 600; }")
        label.hide()
        _warn_labels[id(panel)] = label
    return label


def _place_warning(panel, scroll, control, message):
    label = _warn_label(panel)
    if not message:
        if label.isVisible():
            label.hide()
        return
    anchor = control if control is not None else scroll
    layout = _find_layout(panel.layout(), anchor)
    if layout is not None:
        index = layout.indexOf(label)
        target = layout.indexOf(anchor)
        if index < 0 or index != target - 1:
            if index >= 0:
                layout.removeWidget(label)
            layout.insertWidget(layout.indexOf(anchor), label)  # tuż nad OK/Anuluj
    text = "⚠ " + message
    if label.text() != text:
        label.setText(text)
    if not label.isVisible():
        label.show()


def show_view_banner(message, seconds=12):
    """Komunikat nad widokiem 3D po zatwierdzeniu operacji z uszkodzonym kształtem (etykieta tworzona raz)."""
    global _banner, _banner_token
    area = Gui.getMainWindow().centralWidget()
    if _banner is None or not isValid(_banner):
        _banner = QtWidgets.QLabel(area)
        _banner.setObjectName("CadRibbonShapeBanner")
        _banner.setWordWrap(True)
        _banner.setStyleSheet("#CadRibbonShapeBanner { background: rgba(179,38,30,0.95); color: white;"
                              " border-radius: 6px; padding: 8px 14px; font-weight: 600; }")
    _banner.setText("⚠ " + message)
    _banner.setFixedWidth(min(640, max(320, area.width() - 40)))
    _banner.adjustSize()
    _banner.move(max(10, (area.width() - _banner.width()) // 2), 14)
    _banner.show()
    _banner.raise_()
    _banner_token += 1
    token = _banner_token
    QtCore.QTimer.singleShot(seconds * 1000, lambda: _banner is not None and _banner_token == token and _banner.hide())


def check_shapes(task_views):
    """W oknie zadań: ostrzeżenie nad przyciskami; po zamknięciu okna: komunikat nad widokiem 3D."""
    global _last_edited
    dialog = Gui.Control.activeDialog()
    obj = edited_object() if dialog else None
    message = shape_problem(obj) if obj is not None else None
    if obj is not None:
        _last_edited = (obj.Document.Name, obj.Name)
    elif not dialog and _last_edited is not None:
        doc_name, name = _last_edited
        _last_edited = None
        try:
            done = App.getDocument(doc_name).getObject(name)
        except Exception:
            done = None
        problem = shape_problem(done) if done is not None else None
        if problem:
            show_view_banner("%s: %s" % (done.Label, problem))
    for tv in task_views:
        parts = _parts(tv)
        if parts is None or parts[1] is None:
            continue
        panel, scroll, control = parts
        _place_warning(panel, scroll, control, message if dialog else None)


def update(task_views):
    """Wołane cyklicznie i po zmianach w panelu."""
    if enabled():
        _style(task_views)
    check_shapes(task_views)  # po przestawieniu przycisków: ostrzeżenie ląduje tuż nad nimi


def _style(task_views):
    global _watcher
    for tv in task_views:
        parts = _parts(tv)
        if parts is None:
            continue
        panel, scroll, control = parts
        if id(panel) not in _watched:
            if _watcher is None:
                _watcher = _Watcher()
            panel.installEventFilter(_watcher)
            _watched.add(id(panel))
        if scroll is None:
            continue
        if Gui.Control.activeDialog() and control is not None:
            _buttons_down(panel, scroll, control)
            _style_headers(tv)
        elif scroll.maximumHeight() != 16777215:
            _buttons_up(panel, scroll, None)


def restore(task_views):
    """Opcja wyłączona: przyciski na górę, oryginalne ikony i tytuły."""
    global _originals
    for tv in task_views:
        parts = _parts(tv)
        if parts is not None and parts[1] is not None:
            _buttons_up(*parts)
    for widget, text, icon, size in _originals:
        if isValid(widget):
            widget.setText(text)
            widget.setIcon(icon)
            if size is not None:
                widget.setIconSize(size)
            widget.setProperty("cadribbon_task", None)
    _originals = []
