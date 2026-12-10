# -*- coding: utf-8 -*-
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
"""Oś czasu (historia bryły) na dole okna, jak w Fusion 360.

Operacje aktywnej bryły po kolei (szkice, operacje, elementy pomocnicze). Znacznik stoi za ostatnią
operacją, która wchodzi do bryły (`Tip` w FreeCAD); operacje za znacznikiem są wyszarzone.
- przeciągnięcie znacznika albo przyciski ⏮ ◀ ▶ ⏭ = cofnięcie / przywrócenie historii; nowa operacja
  dodana przy cofniętym znaczniku trafia w to miejsce historii (zachowanie PartDesign),
- klik = zaznaczenie, dwuklik = edycja, prawy klik = menu (edytuj, przesuń znacznik, wyłącz, zmień nazwę, usuń),
- czerwona kreska pod ikoną = operacja z błędem albo uszkodzonym kształtem.

Pasek jest jednym malowanym widżetem: odświeżenie nie tworzy ani nie usuwa widżetów (patrz CLAUDE.md –
usuwanie obiektów z Pythona wywracało FreeCAD). Stan sprawdza cykliczny `tick()` wstążki (podpis stanu).
"""

import FreeCAD as App
import FreeCADGui as Gui

from .cadribbon_i18n import tr
from PySide import QtCore, QtGui, QtWidgets

TOOLBAR_NAME = "CadRibbonTimeline"
CELL = 38  # szerokość pozycji
ICON = 24
PAD_X = 14  # odstęp przed pierwszą pozycją (miejsce na znacznik na początku)
HEIGHT = 46

_timeline = None


def params():
    return App.ParamGet("User parameter:BaseApp/Preferences/Mod/CadRibbon")


def is_solid_feature(obj):
    """Operacja, która może być końcem historii bryły (Tip): PartDesign::Feature poza elementami pomocniczymi."""
    return obj.isDerivedFrom("PartDesign::Feature") and not obj.isDerivedFrom("Part::Datum")


def current_body():
    """Bryła do pokazania: aktywna, potem bryła zaznaczonego obiektu, potem jedyna bryła w dokumencie."""
    doc = App.ActiveDocument
    gdoc = Gui.ActiveDocument
    if doc is None or gdoc is None:
        return None
    try:
        body = gdoc.ActiveView.getActiveObject("pdbody")
    except Exception:
        body = None
    if body is not None:
        return body
    for sel in Gui.Selection.getSelection():
        if sel.isDerivedFrom("PartDesign::Body"):
            return sel
        for parent in sel.InList:
            if parent.isDerivedFrom("PartDesign::Body"):
                return parent
    bodies = [o for o in doc.Objects if o.isDerivedFrom("PartDesign::Body")]
    return bodies[0] if len(bodies) == 1 else None


def alive(obj):
    """Obiekt nadal istnieje (po zamknięciu dokumentu albo usunięciu odwołanie zostaje, a dostęp rzuca wyjątek)."""
    try:
        return obj is not None and obj.Document is not None and bool(obj.Name)
    except Exception:
        return False


def history(body):
    return [o for o in body.Group if not o.isDerivedFrom("App::Origin")]


def type_name(obj):
    from . import cadribbon_task as T
    op = T.OPERATIONS.get(obj.TypeId)
    return op[1] if op else obj.TypeId.split("::")[-1]


def has_problem(obj):
    state = getattr(obj, "State", []) or []
    if any(s in state for s in ("Invalid", "Error")):
        return tr("błąd przeliczenia")
    from . import cadribbon_task as T
    return T.shape_problem(obj)


def move_tip(body, target):
    """Koniec historii bryły na `target` (None = przed pierwszą operacją). Jeden krok cofania."""
    if body is None or Gui.Control.activeDialog():
        return False
    old = body.Tip
    if old == target:
        return True
    doc = body.Document
    doc.openTransaction(tr("Przesuń znacznik osi czasu"))
    try:
        body.Tip = target
        if old is not None and old.ViewObject is not None:
            old.ViewObject.hide()
        if target is not None and target.ViewObject is not None:
            target.ViewObject.show()
        doc.recompute()
    finally:
        doc.commitTransaction()
    return True


def _control_icon(kind, color):
    """Ikony ⏮ ◀ ▶ ⏭ malowane (bez zależności od czcionki)."""
    pm = QtGui.QPixmap(18, 18)
    pm.fill(QtCore.Qt.transparent)
    p = QtGui.QPainter(pm)
    p.setRenderHint(QtGui.QPainter.Antialiasing)
    p.setPen(QtCore.Qt.NoPen)
    p.setBrush(QtGui.QColor(color))

    def tri(x0, x1):
        p.drawPolygon(QtGui.QPolygonF([QtCore.QPointF(x0, 4), QtCore.QPointF(x1, 9), QtCore.QPointF(x0, 14)]))

    if kind == "start":
        p.drawRect(QtCore.QRectF(3, 4, 2, 10))
        tri(14, 6)
    elif kind == "prev":
        tri(13, 5)
    elif kind == "next":
        tri(5, 13)
    else:
        tri(4, 12)
        p.drawRect(QtCore.QRectF(13, 4, 2, 10))
    p.end()
    return QtGui.QIcon(pm)


class Strip(QtWidgets.QWidget):
    """Pozycje historii i znacznik (malowane)."""

    def __init__(self, timeline):
        super().__init__()
        self.timeline = timeline
        self.items = []  # obiekty historii
        self.tip_index = -1  # indeks operacji-końca (-1 = przed pierwszą)
        self.selected = set()
        self.problems = {}
        self.hover = -1
        self.drag_boundary = None  # podczas przeciągania znacznika: granica 0..len(items)
        self.icons = {}
        self.setMouseTracking(True)
        self.setFixedHeight(HEIGHT - 6)

    # ---- geometria ---- #
    def boundary_x(self, boundary):
        return PAD_X + boundary * CELL

    def marker_boundary(self):
        return self.drag_boundary if self.drag_boundary is not None else self.tip_index + 1

    def item_at(self, x):
        i = int((x - PAD_X) // CELL)
        return i if 0 <= i < len(self.items) and x >= PAD_X else -1

    def nearest_boundary(self, x):
        return max(0, min(len(self.items), int(round((x - PAD_X) / CELL))))

    def sizeHint(self):
        return QtCore.QSize(PAD_X * 2 + CELL * max(1, len(self.items)), HEIGHT - 6)

    def icon_for(self, obj):
        from . import cadribbon_task as T
        from . import cadribbon_ui as R
        key = obj.TypeId
        if key not in self.icons:
            op = T.OPERATIONS.get(obj.TypeId)
            icon = R.icon(op[0]) if op else None
            if icon is None or icon.isNull():
                try:
                    icon = obj.ViewObject.Icon
                except Exception:
                    icon = QtGui.QIcon()
            self.icons[key] = icon
        return self.icons[key]

    def prune(self):
        """Usunięte obiekty znikają z osi od razu (pełne odświeżenie zrobi timer)."""
        if not all(alive(o) for o in self.items):
            self.items, self.selected, self.problems, self.tip_index = [], set(), {}, -1
            self.timeline.signature = None
            QtCore.QTimer.singleShot(0, self.timeline.refresh)

    # ---- malowanie ---- #
    def paintEvent(self, ev):
        from . import cadribbon_ui as R
        self.prune()
        dark = R.is_dark()
        accent = QtGui.QColor("#5ea6f5" if dark else "#1f6fd1")
        line = QtGui.QColor(255, 255, 255, 40) if dark else QtGui.QColor(0, 0, 0, 40)
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        h = self.height()
        cy = h // 2
        if not self.items:
            p.setPen(QtGui.QColor(150, 150, 150))
            p.drawText(self.rect().adjusted(PAD_X, 0, 0, 0), QtCore.Qt.AlignVCenter | QtCore.Qt.AlignLeft,
                       self.timeline.empty_text)
            p.end()
            return
        p.setPen(QtGui.QPen(line, 2))
        p.drawLine(PAD_X, cy, self.boundary_x(len(self.items)), cy)
        boundary = self.marker_boundary()
        for i, obj in enumerate(self.items):
            x = self.boundary_x(i)
            cell = QtCore.QRectF(x + 2, 3, CELL - 4, h - 6)
            if i in self.selected or i == self.hover:
                p.setPen(QtCore.Qt.NoPen)
                color = QtGui.QColor(accent)
                color.setAlpha(90 if i in self.selected else 40)
                p.setBrush(color)
                p.drawRoundedRect(cell, 5, 5)
            rolled = i >= boundary
            suppressed = bool(getattr(obj, "Suppressed", False))
            p.setOpacity(0.35 if rolled or suppressed else 1.0)
            target = QtCore.QRect(int(x + (CELL - ICON) / 2), int(cy - ICON / 2), ICON, ICON)
            self.icon_for(obj).paint(p, target)
            p.setOpacity(1.0)
            if suppressed:
                p.setPen(QtGui.QPen(QtGui.QColor(200, 80, 80), 2))
                p.drawLine(target.bottomLeft(), target.topRight())
            if self.problems.get(i):
                p.setPen(QtCore.Qt.NoPen)
                p.setBrush(QtGui.QColor("#e5484d"))
                p.drawRoundedRect(QtCore.QRectF(x + 6, h - 6, CELL - 12, 3), 1.5, 1.5)
        # znacznik: pionowa kreska z uchwytem u góry
        mx = self.boundary_x(boundary)
        p.setPen(QtCore.Qt.NoPen)
        p.setBrush(accent)
        p.drawRoundedRect(QtCore.QRectF(mx - 1.5, 2, 3, h - 4), 1.5, 1.5)
        p.drawRoundedRect(QtCore.QRectF(mx - 5, 1, 10, 8), 2.5, 2.5)
        p.end()

    # ---- mysz ---- #
    def mousePressEvent(self, ev):
        x = ev.position().x()
        if ev.button() == QtCore.Qt.LeftButton and abs(x - self.boundary_x(self.marker_boundary())) <= 7:
            self.drag_boundary = self.marker_boundary()
            self.setCursor(QtCore.Qt.SizeHorCursor)
            return
        i = self.item_at(x)
        if ev.button() == QtCore.Qt.LeftButton and i >= 0:
            self.timeline.select(self.items[i])
        elif ev.button() == QtCore.Qt.RightButton and i >= 0:
            self.timeline.select(self.items[i])
            self.timeline.context_menu(self.items[i], ev.globalPosition().toPoint())

    def mouseMoveEvent(self, ev):
        x = ev.position().x()
        if self.drag_boundary is not None:
            b = self.nearest_boundary(x)
            if b != self.drag_boundary:
                self.drag_boundary = b
                self.update()
            return
        near_marker = abs(x - self.boundary_x(self.marker_boundary())) <= 7
        self.setCursor(QtCore.Qt.SizeHorCursor if near_marker else QtCore.Qt.ArrowCursor)
        i = self.item_at(x)
        if i != self.hover:
            self.hover = i
            self.update()

    def mouseReleaseEvent(self, ev):
        if self.drag_boundary is not None:
            boundary = self.drag_boundary
            self.drag_boundary = None
            self.unsetCursor()
            self.timeline.move_to_boundary(boundary)
            self.update()

    def mouseDoubleClickEvent(self, ev):
        i = self.item_at(ev.position().x())
        if i >= 0:
            self.timeline.edit(self.items[i])

    def leaveEvent(self, ev):
        self.hover = -1
        self.update()

    def event(self, ev):
        if ev.type() == QtCore.QEvent.ToolTip:
            self.prune()
            i = self.item_at(ev.pos().x())
            if i >= 0:
                obj = self.items[i]
                notes = []
                if i >= self.marker_boundary():
                    notes.append(tr("cofnięta (za znacznikiem)"))
                if getattr(obj, "Suppressed", False):
                    notes.append(tr("wyłączona"))
                if self.problems.get(i):
                    notes.append("⚠ " + self.problems[i])
                text = tr("<b>%s</b><br>%s%s<br><i>dwuklik – edycja, prawy klik – menu</i>") % (
                    obj.Label, type_name(obj), ("<br>" + "<br>".join(notes)) if notes else "")
                QtWidgets.QToolTip.showText(ev.globalPos(), text, self)
            else:
                QtWidgets.QToolTip.hideText()
            return True
        return super().event(ev)


class Timeline(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("CadRibbonTimelineBar")
        self.body = None
        self.signature = None
        self.empty_text = tr("Brak bryły – utwórz albo aktywuj bryłę, aby zobaczyć jej historię")
        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(6, 2, 6, 2)
        layout.setSpacing(2)
        self.buttons = {}
        for kind, tip in (("start", tr("Na początek historii")), ("prev", tr("Krok wstecz")),
                          ("next", tr("Krok naprzód")), ("end", tr("Na koniec historii"))):
            b = QtWidgets.QToolButton(self)
            b.setAutoRaise(True)
            b.setToolTip(tip)
            b.setIconSize(QtCore.QSize(18, 18))
            b.clicked.connect(lambda *_, k=kind: self.step(k))
            layout.addWidget(b)
            self.buttons[kind] = b
        self.label = QtWidgets.QLabel(self)
        self.label.setObjectName("CadRibbonTimelineLabel")
        layout.addSpacing(8)
        layout.addWidget(self.label)
        layout.addSpacing(4)
        self.strip = Strip(self)
        self.scroll = QtWidgets.QScrollArea(self)
        self.scroll.setWidget(self.strip)
        self.scroll.setWidgetResizable(False)
        self.scroll.setFrameShape(QtWidgets.QFrame.NoFrame)
        self.scroll.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self.scroll.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
        self.scroll.setFixedHeight(HEIGHT)
        self.scroll.setStyleSheet("QScrollArea, QScrollArea > QWidget > QWidget { background: transparent; }")
        layout.addWidget(self.scroll, 1)
        self.menu = QtWidgets.QMenu(self)  # jedno menu, tylko czyszczone (bez usuwania)
        self.apply_theme()

    def apply_theme(self):
        from . import cadribbon_ui as R
        color = "#d8dde3" if R.is_dark() else "#34404d"
        for kind, b in self.buttons.items():
            b.setIcon(_control_icon(kind, color))
        self.strip.icons = {}

    # ---- stan ---- #
    def state_signature(self, body):
        if body is None:
            return (App.ActiveDocument.Name if App.ActiveDocument else None,)
        items = history(body)
        selected = tuple(sorted(o.Name for o in Gui.Selection.getSelection()))
        return (body.Document.Name, body.Name, body.Label, body.Tip.Name if body.Tip else None, selected,
                tuple((o.Name, o.Label, bool(getattr(o, "Suppressed", False)), tuple(getattr(o, "State", []) or []),
                       self._shape_stamp(o)) for o in items))

    @staticmethod
    def _shape_stamp(obj):
        try:
            return obj.Shape.hashCode() if obj.isDerivedFrom("PartDesign::Feature") else 0
        except Exception:
            return 0

    def refresh(self, force=False):
        body = current_body()
        if body is not None and not alive(body):
            body = None
        sig = self.state_signature(body)
        if sig == self.signature and not force:
            return
        self.signature = sig
        self.body = body
        s = self.strip
        if body is None:
            s.items, s.tip_index, s.selected, s.problems = [], -1, set(), {}
            self.label.setText("")
        else:
            s.items = history(body)
            s.tip_index = s.items.index(body.Tip) if body.Tip in s.items else -1
            names = set(sig[4])
            s.selected = {i for i, o in enumerate(s.items) if o.Name in names}
            s.problems = {i: has_problem(o) for i, o in enumerate(s.items)}
            self.label.setText("<b>%s</b>" % body.Label)
        s.resize(s.sizeHint())
        s.update()
        self.scroll.ensureVisible(s.boundary_x(s.marker_boundary()), 0, 60, 0)
        for kind, b in self.buttons.items():
            b.setEnabled(body is not None and bool(s.items))

    # ---- akcje ---- #
    def solid_before(self, boundary):
        """Ostatnia operacja bryłowa przed granicą (None = początek historii)."""
        for obj in reversed(self.strip.items[:boundary]):
            if is_solid_feature(obj):
                return obj
        return None

    def move_to_boundary(self, boundary):
        if Gui.Control.activeDialog():
            Gui.getMainWindow().statusBar().showMessage(tr("Zakończ bieżącą operację, zanim przesuniesz znacznik"), 4000)
            return False
        ok = move_tip(self.body, self.solid_before(boundary))
        self.refresh(force=True)
        return ok

    def step(self, kind):
        s = self.strip
        if not s.items:
            return
        solids = [i for i, o in enumerate(s.items) if is_solid_feature(o)]
        if kind == "start":
            boundary = 0
        elif kind == "end":
            boundary = len(s.items)
        elif kind == "prev":
            earlier = [i for i in solids if i < s.tip_index]
            boundary = earlier[-1] + 1 if earlier else 0
        else:
            later = [i for i in solids if i > s.tip_index]
            boundary = later[0] + 1 if later else s.tip_index + 1
        self.move_to_boundary(boundary)

    def select(self, obj):
        Gui.Selection.clearSelection()
        Gui.Selection.addSelection(obj)
        self.refresh()

    def edit(self, obj):
        if Gui.Control.activeDialog():
            return
        try:
            Gui.ActiveDocument.setEdit(obj.Name, 0)
        except Exception as exc:
            App.Console.PrintLog("CadRibbon: edycja z osi czasu: %s\n" % exc)

    def toggle_suppress(self, obj):
        if not hasattr(obj, "Suppressed"):
            return
        doc = obj.Document
        doc.openTransaction(tr("Wyłącz / włącz operację"))
        obj.Suppressed = not obj.Suppressed
        doc.recompute()
        doc.commitTransaction()
        self.refresh(force=True)

    def rename(self, obj):
        text, ok = QtWidgets.QInputDialog.getText(Gui.getMainWindow(), tr("Zmień nazwę"), tr("Nowa nazwa:"), text=obj.Label)
        if ok and text.strip():
            doc = obj.Document
            doc.openTransaction(tr("Zmień nazwę"))
            obj.Label = text.strip()
            doc.commitTransaction()
            self.refresh(force=True)

    def delete(self, obj):
        Gui.Selection.clearSelection()
        Gui.Selection.addSelection(obj)
        Gui.runCommand("Std_Delete", 0)
        self.refresh(force=True)

    def context_menu(self, obj, global_pos, run=True):
        """Menu pod prawym przyciskiem. run=False: tylko zbuduj (testy)."""
        m = self.menu
        m.clear()
        busy = bool(Gui.Control.activeDialog())
        act = m.addAction(tr("Edytuj"))
        act.setEnabled(not busy)
        act.triggered.connect(lambda *_: self.edit(obj))
        if is_solid_feature(obj):
            idx = self.strip.items.index(obj)
            act = m.addAction(tr("Przesuń znacznik za tę operację"))
            act.setEnabled(not busy and idx != self.strip.tip_index)
            act.triggered.connect(lambda *_: self.move_to_boundary(idx + 1))
        if hasattr(obj, "Suppressed"):
            act = m.addAction(tr("Włącz operację") if obj.Suppressed else tr("Wyłącz operację"))
            act.setEnabled(not busy)
            act.triggered.connect(lambda *_: self.toggle_suppress(obj))
        m.addSeparator()
        act = m.addAction(tr("Zmień nazwę…"))
        act.triggered.connect(lambda *_: self.rename(obj))
        act = m.addAction(tr("Usuń"))
        act.setEnabled(not busy)
        act.triggered.connect(lambda *_: self.delete(obj))
        if run:
            m.popup(global_pos)
        return m


def install(mw):
    """Pasek na dole okna (QToolBar w dolnym obszarze, jak wstążka u góry)."""
    global _timeline
    if _timeline is not None:
        return _timeline
    toolbar = QtWidgets.QToolBar(tr("Oś czasu (CadRibbon)"), mw)
    toolbar.setObjectName(TOOLBAR_NAME)
    toolbar.setMovable(False)
    toolbar.setFloatable(False)
    toolbar.setAllowedAreas(QtCore.Qt.BottomToolBarArea)
    _timeline = Timeline(toolbar)
    toolbar.addWidget(_timeline)
    mw.addToolBar(QtCore.Qt.BottomToolBarArea, toolbar)
    _timeline.toolbar = toolbar
    apply_visibility()
    return _timeline


def apply_visibility():
    if _timeline is None:
        return
    on = params().GetBool("ShowTimeline", True)
    _timeline.toolbar.setVisible(on)
    _timeline.toolbar.toggleViewAction().setVisible(False)
    if on:
        _timeline.refresh(force=True)


def tick():
    if _timeline is not None and _timeline.toolbar.isVisible():
        _timeline.refresh()
