# -*- coding: utf-8 -*-
"""Okrągłe menu pod prawym przyciskiem w widoku 3D (jak „marking menu” w Fusion 360).

Prawy klik bez ruchu myszy w widoku 3D otwiera 8 najczęstszych komend wokół kursora,
na górze „Powtórz: <ostatnia komenda>”, na dole „Menu FreeCAD…” (zwykłe menu kontekstowe).
Przeciąganie prawym przyciskiem działa jak w FreeCAD: wstrzymane wciśnięcie jest oddawane
nawigacji, gdy tylko mysz się poruszy. W szkicu, podczas operacji i z klawiszami modyfikującymi
prawy przycisk działa bez zmian.
"""

import math

import FreeCAD as App
import FreeCADGui as Gui
from PySide import QtCore, QtGui, QtWidgets

DRAG_PX = 6
FREECAD_MENU = "@freecad_menu"
REPEAT = "@repeat"

# pozycje zgodnie z ruchem wskazówek zegara od góry: (ikona, podpis, komenda)
ITEMS = (
    ("redo.svg", "Powtórz", REPEAT),
    ("sketch.svg", "Utwórz szkic", "CadRibbon_NewSketch"),
    ("pad.svg", "Wyciągnięcie", "PartDesign_Pad"),
    ("hole.svg", "Otwór", "PartDesign_Hole"),
    ("help.svg", "Menu FreeCAD…", FREECAD_MENU),
    ("transform.svg", "Przesuń / obróć", "Std_TransformManip"),
    ("pocket.svg", "Wycięcie", "PartDesign_Pocket"),
    ("fillet.svg", "Zaokrąglenie", "PartDesign_Fillet"),
)

_router = None
_menu = None
last_command = None  # ostatnia komenda uruchomiona z dodatku (dla „Powtórz”)


def params():
    return App.ParamGet("User parameter:BaseApp/Preferences/Mod/CadRibbon")


def remember(command):
    global last_command
    if command and not command.startswith("@"):
        last_command = command


def _label(command):
    import cadribbon_ui as R
    for spec in R.load_layout()["commands"].values():
        if spec["command"] == command:
            return spec["label"]
    cmd = Gui.Command.get(R.split_command(command)[0])
    try:
        return cmd.getInfo().get("menuText", command) if cmd else command
    except Exception:
        return command


def _is_3d_viewport(obj):
    """Widżet widoku 3D FreeCAD: sama przeglądarka albo jej obszar rysowania (zależnie od kompilacji
    FreeCAD to QOpenGLWidget wewnątrz przeglądarki albo sama przeglądarka)."""
    w = obj if isinstance(obj, QtWidgets.QWidget) else None
    for _ in range(3):
        if w is None:
            return False
        if w.metaObject().className() == "Gui::View3DInventorViewer":
            return True
        w = w.parentWidget()
    return False


def radial_block_reason():
    """Dlaczego okrągłe menu nie może się teraz otworzyć (None = może). W każdym workbenchu –
    FreeCAD sam przełącza workbench (np. na Złożenie lub Sketcher), a wstążka wygląda tak samo."""
    if not params().GetBool("RadialMenu", True):
        return "wyłączone w ustawieniach"
    if Gui.Control.activeDialog():
        return "trwa operacja (okno zadań)"
    gdoc = Gui.ActiveDocument
    if gdoc is not None and gdoc.getInEdit() is not None:
        return "edycja obiektu (np. szkicu)"
    return None


def radial_allowed():
    return radial_block_reason() is None


class RadialMenu(QtWidgets.QWidget):
    RX, RY = 178, 114  # przyciski ok. 112x66 px: sąsiednie się nie stykają

    def __init__(self):
        super().__init__(None, QtCore.Qt.Popup | QtCore.Qt.FramelessWindowHint)
        self.setObjectName("CadRibbonRadial")
        self.resize(2 * self.RX + 150, 2 * self.RY + 120)
        self.buttons = []
        for icon_file, label, command in ITEMS:
            b = QtWidgets.QToolButton(self)
            b.setObjectName("CadRibbonRadialBtn")
            b.setToolButtonStyle(QtCore.Qt.ToolButtonTextUnderIcon)
            b.setIconSize(QtCore.QSize(32, 32))
            b.setFocusPolicy(QtCore.Qt.NoFocus)
            b.clicked.connect(lambda *_, c=command: self.choose(c))
            self.buttons.append((b, icon_file, label, command))
        self.center = QtWidgets.QToolButton(self)
        self.center.setObjectName("CadRibbonRadialCenter")
        self.center.setText("✕")
        self.center.setToolTip("Zamknij (Esc)")
        self.center.clicked.connect(self.close)
        self.viewport = None
        self.pos_in_viewport = None

    def apply_style(self):
        import cadribbon_ui as R
        dark = R.is_dark()
        bg, fg, border = ("#2f353d", "#e5e9ee", "#4a525c") if dark else ("#ffffff", "#1d2733", "#c9d2dc")
        accent = "#5ea6f5" if dark else "#1f6fd1"
        self.setStyleSheet(
            "#CadRibbonRadialBtn { background: %s; color: %s; border: 1px solid %s; border-radius: 9px;"
            " padding: 4px 8px; font-size: 9pt; min-width: 92px; }"
            "#CadRibbonRadialBtn:hover { border: 2px solid %s; }"
            "#CadRibbonRadialBtn:disabled { color: gray; }"
            "#CadRibbonRadialCenter { background: %s; color: %s; border: 1px solid %s; border-radius: 16px;"
            " min-width: 32px; min-height: 32px; font-size: 11pt; }" % (bg, fg, border, accent, bg, fg, border))

    def popup_at(self, global_pos, viewport, pos_in_viewport):
        import cadribbon_ui as R
        self.viewport, self.pos_in_viewport = viewport, pos_in_viewport
        self.apply_style()
        for b, icon_file, label, command in self.buttons:
            if command == REPEAT:
                b.setIcon(R.icon(icon_file))
                b.setText("Powtórz\n%s" % _label(last_command) if last_command else "Powtórz")
                b.setEnabled(last_command is not None)
            else:
                b.setIcon(R.icon(icon_file))
                b.setText(label)
                b.setEnabled(command == FREECAD_MENU or R.command_state(command)[0])
            b.adjustSize()
        cx, cy = self.width() // 2, self.height() // 2
        region = QtGui.QRegion()
        for i, (b, *_rest) in enumerate(self.buttons):
            a = math.radians(-90 + i * 360 / len(self.buttons))
            x = int(cx + self.RX * math.cos(a) - b.width() / 2)
            y = int(cy + self.RY * math.sin(a) - b.height() / 2)
            b.move(x, y)
            outline = QtGui.QPainterPath()
            outline.addRoundedRect(QtCore.QRectF(b.geometry()), 9, 9)  # maska z zaokrąglonymi rogami
            region = region.united(QtGui.QRegion(outline.toFillPolygon().toPolygon()))
        self.center.adjustSize()
        self.center.move(cx - self.center.width() // 2, cy - self.center.height() // 2)
        region = region.united(QtGui.QRegion(self.center.geometry(), QtGui.QRegion.Ellipse))
        self.setMask(region)  # okno w kształcie przycisków – bez przezroczystości od menedżera okien
        screen = QtGui.QGuiApplication.screenAt(global_pos) or QtGui.QGuiApplication.primaryScreen()
        geo = screen.availableGeometry()
        x = max(geo.left(), min(global_pos.x() - cx, geo.right() - self.width()))
        y = max(geo.top(), min(global_pos.y() - cy, geo.bottom() - self.height()))
        self.move(x, y)
        self.show()
        self.raise_()

    def choose(self, command):
        self.close()
        if command == FREECAD_MENU:
            QtCore.QTimer.singleShot(0, lambda: _router and _router.freecad_menu(self.viewport, self.pos_in_viewport))
            return
        if command == REPEAT:
            command = last_command
        if command:
            import cadribbon_ui as R
            QtCore.QTimer.singleShot(0, lambda: R.run_command(command))


class RightClickRouter(QtCore.QObject):
    """Wstrzymuje prawe wciśnięcie w widoku 3D: bez ruchu -> okrągłe menu, z ruchem -> nawigacja FreeCAD."""

    def __init__(self):
        super().__init__()
        self.held = None  # (viewport, pozycja, pozycja globalna)
        self.passthrough = False

    def _send(self, vp, etype, pos, buttons):
        ev = QtGui.QMouseEvent(etype, pos, vp.mapToGlobal(pos), QtCore.Qt.RightButton, buttons, QtCore.Qt.NoModifier)
        self.passthrough = True
        try:
            QtWidgets.QApplication.sendEvent(vp, ev)
        finally:
            self.passthrough = False

    def freecad_menu(self, vp, pos):
        """Zwykłe menu kontekstowe FreeCAD: odtworzenie prawego kliku, a gdy to nie wystarczy –
        zdarzenie menu kontekstowego (zależy od stylu nawigacji i kompilacji FreeCAD)."""
        if vp is None:
            return
        self._send(vp, QtCore.QEvent.MouseButtonPress, pos, QtCore.Qt.RightButton)
        self._send(vp, QtCore.QEvent.MouseButtonRelease, pos, QtCore.Qt.NoButton)
        if QtWidgets.QApplication.activePopupWidget() is None:
            point = pos.toPoint() if hasattr(pos, "toPoint") else pos
            ev = QtGui.QContextMenuEvent(QtGui.QContextMenuEvent.Mouse, point, vp.mapToGlobal(point))
            self.passthrough = True
            try:
                QtWidgets.QApplication.sendEvent(vp, ev)
            finally:
                self.passthrough = False

    def eventFilter(self, obj, ev):
        if self.passthrough:
            return False
        etype = ev.type()
        if etype not in (QtCore.QEvent.MouseButtonPress, QtCore.QEvent.MouseButtonRelease, QtCore.QEvent.MouseMove,
                         QtCore.QEvent.ContextMenu):
            return False
        if not _is_3d_viewport(obj):
            return False
        if etype == QtCore.QEvent.ContextMenu:
            # prawdziwy klik: Qt dorabia „menu kontekstowe” – FreeCAD nie może otworzyć na nie swojego menu
            return self.held is not None or radial_allowed()
        if etype == QtCore.QEvent.MouseButtonPress:
            if ev.button() == QtCore.Qt.RightButton and ev.modifiers() == QtCore.Qt.NoModifier:
                reason = radial_block_reason()
                if reason is None:
                    self.held = (obj, ev.position(), ev.globalPosition().toPoint())
                    return True  # wstrzymane – zdecydujemy przy ruchu albo puszczeniu
                App.Console.PrintLog("CadRibbon: okrągłe menu pominięte – %s\n" % reason)
            return False
        if self.held is None or self.held[0] is not obj:
            return False
        vp, pos, gpos = self.held
        if etype == QtCore.QEvent.MouseMove:
            if (ev.position() - pos).manhattanLength() > DRAG_PX:
                self.held = None
                self._send(vp, QtCore.QEvent.MouseButtonPress, pos, QtCore.Qt.RightButton)  # przeciąganie: oddaj FreeCAD
            return False
        if etype == QtCore.QEvent.MouseButtonRelease and ev.button() == QtCore.Qt.RightButton:
            self.held = None
            global _menu
            if _menu is None:
                _menu = RadialMenu()
            _menu.popup_at(gpos, vp, pos)
            return True
        return False


def install():
    global _router
    if _router is None:
        _router = RightClickRouter()
        QtWidgets.QApplication.instance().installEventFilter(_router)
    return _router
