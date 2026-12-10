# -*- coding: utf-8 -*-
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
"""Okrągłe menu pod prawym przyciskiem w widoku 3D (jak „marking menu” w Fusion 360).

Prawy klik bez ruchu myszy otwiera wokół kursora komendy zależne od tego, co jest pod kursorem
(ściana, krawędź, szkic, bryła albo puste miejsce), na górze „Powtórz: <ostatnia komenda>”,
a pod okręgiem listę (Szukaj komendy, Ukryj, Izoluj, Dopasuj widok, Menu FreeCAD…).
Element pod kursorem zostaje zaznaczony, żeby komendy działały na nim.

Przeciąganie prawym przyciskiem działa jak w FreeCAD: wstrzymane wciśnięcie jest oddawane
nawigacji, gdy tylko mysz się poruszy. W edycji szkicu prawy przycisk należy do FreeCAD (kończy
rysowanie); tylko gdy FreeCAD chce pokazać swoje menu, zastępuje je okrągłe menu szkicu.
Podczas operacji i z klawiszami modyfikującymi prawy przycisk działa bez zmian.
"""

import math
import time
from functools import partial

import FreeCAD as App
import FreeCADGui as Gui

from .cadribbon_i18n import tr
from PySide import QtCore, QtGui, QtWidgets

DRAG_PX = 6
FREECAD_MENU = "@freecad_menu"
REPEAT = "@repeat"
SEARCH = "@search"
EDIT = "@edit"
ACTIVATE = "@activate"
ISOLATE = "@isolate"
CORNER_FILLET = "@corner_fillet"
CORNER_CHAMFER = "@corner_chamfer"
UNISOLATE = "@unisolate"

# okrąg: pozycja N to zawsze „Powtórz”; dalej 7 pozycji zgodnie z ruchem wskazówek zegara (NE … NW)
RING = {
    "none": (("sketch.svg", tr("Utwórz szkic"), "CadRibbon_NewSketch"), ("pad.svg", tr("Wyciągnięcie"), "PartDesign_Pad"),
             ("hole.svg", tr("Otwór"), "PartDesign_Hole"), ("measure.svg", tr("Pomiar"), "Std_Measure"),
             ("transform.svg", tr("Przesuń / obróć"), "Std_TransformManip"), ("pocket.svg", tr("Wycięcie"), "PartDesign_Pocket"),
             ("fillet.svg", tr("Zaokrąglenie"), "PartDesign_Fillet")),
    "face": (("sketch.svg", tr("Szkic na ścianie"), "CadRibbon_NewSketch"), ("pad.svg", tr("Wyciągnij ścianę"), "PartDesign_Pad"),
             ("shell.svg", tr("Skorupa"), "PartDesign_Thickness"), ("measure.svg", tr("Pomiar"), "Std_Measure"),
             ("draft.svg", tr("Pochylenie"), "PartDesign_Draft"), ("pocket.svg", tr("Wycięcie"), "PartDesign_Pocket"),
             ("datum_plane.svg", tr("Płaszczyzna odsunięta"), "PartDesign_Plane")),
    # ściana zakrzywiona (walec, zaokrąglenie…): szkicu na niej nie zrobisz
    "face_curved": (("fillet.svg", tr("Zaokrąglij krawędzie ściany"), "PartDesign_Fillet"),
                    ("chamfer.svg", tr("Fazuj krawędzie ściany"), "PartDesign_Chamfer"),
                    ("datum_line.svg", tr("Oś (np. walca)"), "PartDesign_Line"), ("measure.svg", tr("Pomiar"), "Std_Measure"),
                    ("datum_plane.svg", tr("Płaszczyzna styczna"), "PartDesign_Plane"), ("shell.svg", tr("Skorupa"), "PartDesign_Thickness"),
                    ("draft.svg", tr("Pochylenie"), "PartDesign_Draft")),
    "edge": (("fillet.svg", tr("Zaokrąglenie"), "PartDesign_Fillet"), ("chamfer.svg", tr("Fazowanie"), "PartDesign_Chamfer"),
             ("datum_line.svg", tr("Oś na krawędzi"), "PartDesign_Line"), ("measure.svg", tr("Pomiar"), "Std_Measure"),
             ("datum_point.svg", tr("Punkt na krawędzi"), "PartDesign_Point"),
             ("datum_plane.svg", tr("Płaszczyzna prostopadła"), "PartDesign_Plane")),
    # narożnik (wierzchołek): zaokrąglenie/fazowanie wszystkich krawędzi, które się w nim schodzą
    "vertex": (("fillet.svg", tr("Zaokrąglij narożnik"), CORNER_FILLET), ("chamfer.svg", tr("Fazuj narożnik"), CORNER_CHAMFER),
               ("datum_point.svg", tr("Punkt w narożniku"), "PartDesign_Point"), ("measure.svg", tr("Pomiar"), "Std_Measure"),
               ("local_cs.svg", tr("Układ współrzędnych"), "PartDesign_CoordinateSystem")),
    # płaszczyzna bazowa lub pomocnicza
    "plane": (("sketch.svg", tr("Szkic na płaszczyźnie"), "CadRibbon_NewSketch"),
              ("datum_plane.svg", tr("Płaszczyzna odsunięta"), "PartDesign_Plane"),
              ("datum_line.svg", tr("Oś na płaszczyźnie"), "PartDesign_Line"), ("measure.svg", tr("Pomiar"), "Std_Measure"),
              ("datum_point.svg", tr("Punkt na płaszczyźnie"), "PartDesign_Point"), ("prefs.svg", tr("Edytuj płaszczyznę"), EDIT)),
    "axis": (("datum_plane.svg", tr("Płaszczyzna przez oś"), "PartDesign_Plane"),
             ("datum_line.svg", tr("Oś odsunięta"), "PartDesign_Line"), ("datum_point.svg", tr("Punkt na osi"), "PartDesign_Point"),
             ("measure.svg", tr("Pomiar"), "Std_Measure"), ("prefs.svg", tr("Edytuj oś"), EDIT)),
    "point": (("datum_plane.svg", tr("Płaszczyzna przez punkt"), "PartDesign_Plane"),
              ("datum_line.svg", tr("Oś przez punkt"), "PartDesign_Line"), ("datum_point.svg", tr("Punkt odsunięty"), "PartDesign_Point"),
              ("local_cs.svg", tr("Układ współrzędnych"), "PartDesign_CoordinateSystem"), ("prefs.svg", tr("Edytuj punkt"), EDIT)),
    "sketch": (("sketch.svg", tr("Edytuj szkic"), EDIT), ("pad.svg", tr("Wyciągnięcie"), "PartDesign_Pad"),
               ("revolve.svg", tr("Obrót"), "PartDesign_Revolution"), ("hole.svg", tr("Otwór"), "PartDesign_Hole"),
               ("groove.svg", tr("Rowek obrotowy"), "PartDesign_Groove"), ("pocket.svg", tr("Wycięcie"), "PartDesign_Pocket"),
               ("loft.svg", tr("Przejście"), "PartDesign_AdditiveLoft")),
    "body": (("body.svg", tr("Aktywuj bryłę"), ACTIVATE), ("sketch.svg", tr("Utwórz szkic"), "CadRibbon_NewSketch"),
             ("mirror.svg", tr("Lustro"), "PartDesign_Mirrored"), ("measure.svg", tr("Pomiar"), "Std_Measure"),
             ("pattern_linear.svg", tr("Szyk liniowy"), "PartDesign_LinearPattern"),
             ("pattern_polar.svg", tr("Szyk kołowy"), "PartDesign_PolarPattern"),
             ("transform.svg", tr("Przesuń / obróć"), "Std_TransformManip")),
    "in_sketch": (("sk_line.svg", tr("Linia"), "Sketcher_CreateLine"), ("sk_rect.svg", tr("Prostokąt"), "Sketcher_CreateRectangle"),
                  ("sk_circle.svg", tr("Okrąg"), "Sketcher_CreateCircle"), ("c_dimension.svg", tr("Wymiar"), "Sketcher_Dimension"),
                  ("sk_trim.svg", tr("Przytnij"), "Sketcher_Trimming"), ("sk_arc.svg", tr("Łuk"), "Sketcher_CreateArc"),
                  ("sk_leave.svg", tr("Zakończ szkic"), "Sketcher_LeaveSketch")),
}
# lista pod okręgiem
LIST_MODEL = ((tr("Szukaj komendy…"), SEARCH, "U"), (tr("Ukryj zaznaczone"), "Std_HideSelection", ""),
              (tr("Izoluj zaznaczone"), ISOLATE, ""), (tr("Dopasuj widok"), "Std_ViewFitAll", ""),
              (tr("Menu FreeCAD…"), FREECAD_MENU, ""))
LIST_SKETCH = ((tr("Zbieżność"), "Sketcher_ConstrainCoincidentUnified", ""), (tr("Poziomo / pionowo"), "Sketcher_ConstrainHorVer", ""),
               (tr("Styczność"), "Sketcher_ConstrainTangent", ""), (tr("Linia konstrukcyjna"), "Sketcher_ToggleConstruction", "X"),
               (tr("Szukaj komendy…"), SEARCH, "U"), (tr("Menu FreeCAD…"), FREECAD_MENU, ""))

_router = None
_menu = None
last_command = None  # ostatnia komenda uruchomiona z dodatku (dla „Powtórz”)
_isolated = []  # obiekty ukryte przez „Izoluj”


def params():
    return App.ParamGet("User parameter:BaseApp/Preferences/Mod/CadRibbon")


def remember(command):
    global last_command
    if command and not command.startswith("@"):
        last_command = command


def _label(command):
    from . import cadribbon_ui as R
    for spec in R.load_layout()["commands"].values():
        if spec["command"] == command:
            return tr(spec["label"])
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


def _editing_sketch():
    gdoc = Gui.ActiveDocument
    vp = gdoc.getInEdit() if gdoc is not None else None
    obj = getattr(vp, "Object", None) if vp is not None else None
    return obj is not None and obj.isDerivedFrom("Sketcher::SketchObject")


def radial_block_reason():
    """Dlaczego okrągłe menu nie może się teraz otworzyć (None = może). Działa w każdym workbenchu –
    FreeCAD sam przełącza workbench (np. na Złożenie lub Sketcher), a wstążka wygląda tak samo."""
    if not params().GetBool("RadialMenu", True):
        return tr("wyłączone w ustawieniach")
    if Gui.Control.activeDialog() and not _editing_sketch():
        return tr("trwa operacja (okno zadań)")
    gdoc = Gui.ActiveDocument
    if gdoc is not None and gdoc.getInEdit() is not None:
        return "edycja obiektu (np. szkicu)"
    return None


def radial_allowed():
    return radial_block_reason() is None


# --------------------------------------------------------------------------- #
# kontekst: co jest pod kursorem
# --------------------------------------------------------------------------- #
def _element_shape(obj, element):
    try:
        return obj.Shape.getElement(element)
    except Exception:
        return None


def _kind(obj, sub):
    """obj: obiekt-liść (właściciel elementu), sub: ścieżka kończąca się elementem (Face3, Edge1, Vertex2)."""
    last = (sub or "").rstrip(".").split(".")[-1]
    if obj is None:
        return "none"
    if obj.isDerivedFrom("Sketcher::SketchObject"):
        return "sketch"
    if obj.isDerivedFrom("App::Plane") or obj.isDerivedFrom("PartDesign::Plane"):
        return "plane"
    if obj.isDerivedFrom("App::Line") or obj.isDerivedFrom("PartDesign::Line"):
        return "axis"
    if obj.isDerivedFrom("App::Point") or obj.isDerivedFrom("PartDesign::Point"):
        return "point"
    if last.startswith("Vertex"):
        return "vertex"
    if last.startswith("Edge"):
        return "edge"
    if last.startswith("Face"):
        face = _element_shape(obj, last)
        planar = face is not None and getattr(face.Surface, "TypeId", "") == "Part::GeomPlane"
        return "face" if planar or face is None else "face_curved"
    if obj.isDerivedFrom("PartDesign::Body") or obj.isDerivedFrom("App::Part"):
        return "body"
    return "none"


def split_sub(sub):
    """„Body.Box.Face3” -> („Body.Box.”, „Face3”). FreeCAD 26 dokleja nazwę topologiczną:
    „Body.Box.;Vertex7;:M(…);FUS;:H…,V.Vertex7” – ścieżka obiektów kończy się przed pierwszym „;”."""
    sub = sub or ""
    element = sub.rsplit(".", 1)[-1]
    if ";" in sub:
        return sub[:sub.index(";")], element
    path, _, _ = sub.rpartition(".")
    return (path + "." if path else ""), element


def _leaf(top, sub):
    """Obiekt-liść ścieżki „Body.Box.Face3” liczonej od obiektu top."""
    path, _element = split_sub(sub)
    if not path:
        return top
    try:
        return top.getSubObject(path, retType=1) or top
    except Exception:
        return top


RANK = {"Vertex": 0, "Edge": 1, "Face": 2}
PICK_OFFSETS = [(0, 0)] + [(round(r * dx), round(r * dy)) for r in (3, 6)
                           for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7))]


def pick(view, vp, pos):
    """Element pod kursorem jak przy podświetleniu FreeCAD: najpierw podświetlenie (to widzi użytkownik),
    potem próbki wokół kursora (promień ok. 6 px) z pierwszeństwem wierzchołek > krawędź > ściana –
    sam piksel pod kursorem przy narożniku trafia zwykle w krawędź albo ścianę.
    Zwraca (dokument, obiekt najwyższy, ścieżka, obiekt-liść) albo None."""
    pre = Gui.Selection.getPreselection()
    try:
        if pre is not None and pre.ObjectName and pre.SubElementNames and pre.SubElementNames[0]:
            doc = App.getDocument(pre.DocumentName)
            top = doc.getObject(pre.ObjectName)
            sub = pre.SubElementNames[0]
            if top is not None:
                return doc, top, sub, _leaf(top, sub)
    except Exception:
        pass
    best = None
    for dx, dy in PICK_OFFSETS:
        try:
            info = view.getObjectInfo((int(pos.x()) + dx, int(vp.height() - pos.y()) - dy))
        except Exception:
            info = None
        if not info or not info.get("Object"):
            continue
        element = info.get("Component") or ""
        rank = next((v for k, v in RANK.items() if element.startswith(k)), 3)
        if best is None or rank < best[0]:
            best = (rank, info)
        if rank == 0:
            break
    if best is None:
        return None
    info = best[1]
    doc = App.getDocument(info["Document"])
    leaf = doc.getObject(info["Object"])
    parent = info.get("ParentObject")
    if parent is not None and info.get("SubName"):
        return doc, parent, info["SubName"], leaf  # SubName jest względem ParentObject (np. komponentu)
    return doc, leaf, info.get("Component") or "", leaf


def context_at(vp, pos):
    """Rodzaj kontekstu dla menu; element pod kursorem zostaje zaznaczony (jak w Fusion).
    Jeśli był już zaznaczony (np. kilka krawędzi), zaznaczenie zostaje."""
    view = Gui.ActiveDocument.ActiveView if Gui.ActiveDocument else None
    hit = pick(view, vp, pos) if view is not None else None
    if hit is not None:
        doc, top, sub, leaf = hit
        kind = _kind(leaf, sub)
        already = any(s.Object.Name == top.Name and sub in s.SubElementNames
                      for s in Gui.Selection.getSelectionEx("", 0))
        if not already:
            Gui.Selection.clearSelection()
            Gui.Selection.addSelection(doc.Name, top.Name, sub)
        return kind
    sel = Gui.Selection.getSelectionEx()
    if sel:
        s = sel[0]
        return _kind(s.Object, s.SubElementNames[0] if s.SubElementNames else "")
    return "none"


# --------------------------------------------------------------------------- #
# akcje specjalne
# --------------------------------------------------------------------------- #
def isolate():
    """Pokazuje tylko zaznaczone (i obiekty, które je zawierają); resztę ukrywa do „Zakończ izolację”."""
    global _isolated
    doc = App.ActiveDocument
    sel = [s.Object for s in Gui.Selection.getSelectionEx()]
    if doc is None or not sel:
        return
    keep = set()
    for obj in sel:
        keep.add(obj.Name)
        for parent in obj.InListRecursive:
            keep.add(parent.Name)
        body = obj.getParentGeoFeatureGroup() if hasattr(obj, "getParentGeoFeatureGroup") else None
        while body is not None:
            keep.add(body.Name)
            body = body.getParentGeoFeatureGroup()
    hidden = []
    for obj in doc.Objects:
        vo = obj.ViewObject
        if obj.Name in keep or vo is None or not vo.Visibility or obj.InList:
            continue  # ukrywamy tylko obiekty najwyższego poziomu (komponenty, bryły luzem)
        vo.Visibility = False
        hidden.append(obj.Name)
    _isolated = [(doc.Name, n) for n in hidden]


def unisolate():
    global _isolated
    for doc_name, name in _isolated:
        try:
            App.getDocument(doc_name).getObject(name).ViewObject.Visibility = True
        except Exception:
            pass
    _isolated = []


def corner_edges():
    """Zaznaczone wierzchołki -> krawędzie, które się w nich schodzą (zaokrąglenie/fazowanie narożnika)."""
    import Part
    picked = []
    for s in Gui.Selection.getSelectionEx("", 0):
        for sub in s.SubElementNames:
            prefix, element = split_sub(sub)
            if not element.startswith("Vertex"):
                picked.append((s.DocumentName, s.ObjectName, sub))
                continue
            leaf = _leaf(s.Object, sub)
            shape = leaf.Shape
            vertex = shape.getElement(element)
            edges = shape.ancestorsOfType(vertex, Part.Edge)
            for i, edge in enumerate(shape.Edges):
                if any(edge.isSame(e) for e in edges):
                    picked.append((s.DocumentName, s.ObjectName, "%sEdge%d" % (prefix, i + 1)))
    Gui.Selection.clearSelection()
    for doc_name, obj_name, sub in picked:
        Gui.Selection.addSelection(doc_name, obj_name, sub)


def editable_selection():
    """„Edytuj” tylko dla obiektów z własnym oknem (szkic, elementy pomocnicze), nie dla płaszczyzn bazowych."""
    sel = Gui.Selection.getSelectionEx()
    return bool(sel) and (sel[0].Object.isDerivedFrom("Part::Datum")
                          or sel[0].Object.isDerivedFrom("Sketcher::SketchObject"))


def run_action(action):
    from . import cadribbon_ui as R
    if action == SEARCH:
        from . import cadribbon_search
        cadribbon_search.open_search()
    elif action == EDIT:
        Gui.runCommand("Std_Edit", 0)
    elif action in (CORNER_FILLET, CORNER_CHAMFER):
        corner_edges()
        R.run_command("PartDesign_Fillet" if action == CORNER_FILLET else "PartDesign_Chamfer")
    elif action == ACTIVATE:
        from . import cadribbon_commands as C
        for s in Gui.Selection.getSelectionEx():
            body = s.Object if s.Object.isDerivedFrom("PartDesign::Body") else None
            if body is None and s.Object.isDerivedFrom("App::Part"):
                body = next((o for o in s.Object.Group if o.isDerivedFrom("PartDesign::Body")), None)
            if body is not None:
                C._activate_body(body)
                break
    elif action == ISOLATE:
        isolate()
    elif action == UNISOLATE:
        unisolate()
    else:
        R.run_command(action)


# --------------------------------------------------------------------------- #
# okno menu
# --------------------------------------------------------------------------- #
TRANSLUCENT = None  # None: wykryj kompozytor; True/False: wymuś (testy)
_composited = None


def composited():
    """Czy okna mogą być przezroczyste (działa kompozytor). Wayland zawsze; X11 – gdy ktoś trzyma
    selekcję _NET_WM_CM_S<ekran>. Bez kompozytora przezroczyste tło byłoby czarne."""
    global _composited
    if TRANSLUCENT is not None:
        return TRANSLUCENT
    if _composited is None:
        platform = QtGui.QGuiApplication.platformName()
        _composited = platform.startswith("wayland")
        if platform == "xcb":
            try:
                import ctypes
                import ctypes.util
                x11 = ctypes.CDLL(ctypes.util.find_library("X11") or "libX11.so.6")
                x11.XOpenDisplay.restype = ctypes.c_void_p
                x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
                x11.XDefaultScreen.argtypes = [ctypes.c_void_p]
                x11.XInternAtom.restype = ctypes.c_ulong
                x11.XInternAtom.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
                x11.XGetSelectionOwner.restype = ctypes.c_ulong
                x11.XGetSelectionOwner.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
                x11.XCloseDisplay.argtypes = [ctypes.c_void_p]
                dpy = x11.XOpenDisplay(None)
                if dpy:
                    atom = x11.XInternAtom(dpy, b"_NET_WM_CM_S%d" % x11.XDefaultScreen(dpy), 0)
                    _composited = x11.XGetSelectionOwner(dpy, atom) != 0
                    x11.XCloseDisplay(dpy)
            except Exception as exc:
                App.Console.PrintLog("CadRibbon: wykrywanie kompozytora: %s\n" % exc)
    return _composited


class RadialMenu(QtWidgets.QWidget):
    RX, RY = 178, 114  # przyciski ok. 112x66 px: sąsiednie się nie stykają
    CENTER = 34  # średnica przycisku „✕”

    def __init__(self, translucent=False):
        super().__init__(None, QtCore.Qt.Popup | QtCore.Qt.FramelessWindowHint | QtCore.Qt.NoDropShadowWindowHint)
        self.setObjectName("CadRibbonRadial")
        # z kompozytorem: przezroczyste okno bez maski, krawędzie przycisków wygładzone, lekki cień
        # (klik w puste miejsce zamyka menu). Bez kompozytora: okno przycięte maską (krawędzie ząbkowane).
        self.translucent = translucent
        if translucent:
            self.setAttribute(QtCore.Qt.WA_TranslucentBackground)
        self.buttons = []  # (przycisk, ikona, podpis, akcja) – okrąg, bieżące menu
        self.list_buttons = []  # (przycisk, podpis, akcja) – lista pod okręgiem, bieżące menu
        self.ring_pool, self.list_pool = [], []  # wszystkie utworzone przyciski (ukryte, gdy zbędne)
        self.center = QtWidgets.QToolButton(self)
        self.center.setObjectName("CadRibbonRadialCenter")
        self.center.setText("✕")
        self.center.setToolTip(tr("Zamknij (Esc)"))
        self.center.setFixedSize(self.CENTER, self.CENTER)
        self.center.clicked.connect(self.close)
        self.viewport = None
        self.pos_in_viewport = None
        self.context = "none"

    def apply_style(self):
        from . import cadribbon_ui as R
        dark = R.is_dark()
        bg, fg, border = ("#2f353d", "#e5e9ee", "#4a525c") if dark else ("#ffffff", "#1d2733", "#c9d2dc")
        accent = "#5ea6f5" if dark else "#1f6fd1"
        self.setStyleSheet(
            "#CadRibbonRadialBtn { background: %(bg)s; color: %(fg)s; border: 1px solid %(border)s; border-radius: 9px;"
            " padding: 4px 8px; font-size: 9pt; min-width: 92px; }"
            "#CadRibbonRadialBtn:hover, #CadRibbonRadialItem:hover { border: 2px solid %(accent)s; }"
            "#CadRibbonRadialBtn:disabled, #CadRibbonRadialItem:disabled { color: gray; }"
            "#CadRibbonRadialItem { background: %(bg)s; color: %(fg)s; border: 1px solid %(border)s; border-radius: 6px;"
            " padding: 4px 10px; font-size: 9pt; text-align: left; }"
            "#CadRibbonRadialCenter { background: %(bg)s; color: %(fg)s; border: 1px solid %(border)s;"
            " border-radius: %(r)dpx; padding: 0px; font-size: 11pt; }"
            "#CadRibbonRadialCenter:hover { border: 2px solid %(accent)s; }"
            % dict(bg=bg, fg=fg, border=border, accent=accent, r=self.CENTER // 2))

    def paintEvent(self, ev):
        """Przezroczyste okno: miękki cień pod przyciskami malowany tutaj (bez QGraphicsEffect –
        efekty tworzone w Pythonie i usuwane razem z przyciskami wywracały FreeCAD w PySide)."""
        if not self.translucent:
            return super().paintEvent(ev)
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        painter.setPen(QtCore.Qt.NoPen)
        shapes = [(b.geometry(), 9) for b, *_ in self.buttons] + [(b.geometry(), 6) for b, *_ in self.list_buttons]
        shapes.append((self.center.geometry(), self.CENTER // 2))
        for k in range(1, 6):
            painter.setBrush(QtGui.QColor(0, 0, 0, 26 - 4 * k))
            for geo, r in shapes:
                painter.drawRoundedRect(QtCore.QRectF(geo).adjusted(-k, -k + 2, k, k + 2), r + k, r + k)
        painter.end()

    def mousePressEvent(self, ev):
        self.close()  # klik w puste miejsce między przyciskami
        ev.accept()

    # Przyciski powstają raz i są używane ponownie (bez deleteLater przy każdym otwarciu).
    def _ring_button(self, i):
        while len(self.ring_pool) <= i:
            b = QtWidgets.QToolButton(self)
            b.setObjectName("CadRibbonRadialBtn")
            b.setToolButtonStyle(QtCore.Qt.ToolButtonTextUnderIcon)
            b.setIconSize(QtCore.QSize(32, 32))
            b.setFocusPolicy(QtCore.Qt.NoFocus)
            b.clicked.connect(partial(self._ring_clicked, len(self.ring_pool)))
            self.ring_pool.append(b)
        return self.ring_pool[i]

    def _list_button(self, i):
        while len(self.list_pool) <= i:
            b = QtWidgets.QPushButton(self)
            b.setObjectName("CadRibbonRadialItem")
            b.setFocusPolicy(QtCore.Qt.NoFocus)
            b.setFlat(True)
            b.clicked.connect(partial(self._list_clicked, len(self.list_pool)))
            self.list_pool.append(b)
        return self.list_pool[i]

    def _ring_clicked(self, i, *_):
        if i < len(self.buttons):
            action = self.buttons[i][3]
            self.choose(last_command if action == REPEAT else action)

    def _list_clicked(self, i, *_):
        if i < len(self.list_buttons):
            self.choose(self.list_buttons[i][2])

    def popup_at(self, global_pos, viewport, pos_in_viewport, context="none"):
        from . import cadribbon_ui as R
        self.viewport, self.pos_in_viewport, self.context = viewport, pos_in_viewport, context
        self.apply_style()
        self.buttons, self.list_buttons = [], []
        ring = [("redo.svg", tr("Powtórz"), REPEAT)] + list(RING.get(context, RING["none"]))
        for i, (icon_file, label, action) in enumerate(ring):
            b = self._ring_button(i)
            b.setIcon(R.icon(icon_file))
            if action == REPEAT:
                b.setText(tr("Powtórz\n%s") % _label(last_command) if last_command else tr("Powtórz"))
                b.setEnabled(last_command is not None)
            else:
                b.setText(label)
                if action == EDIT:
                    b.setEnabled(editable_selection())
                else:
                    b.setEnabled(action.startswith("@") or R.command_state(action)[0])
            b.adjustSize()
            b.show()
            self.buttons.append((b, icon_file, label, action))
        for b in self.ring_pool[len(ring):]:
            b.hide()
        entries = LIST_SKETCH if context == "in_sketch" else LIST_MODEL
        for i, (label, action, key) in enumerate(entries):
            if action == ISOLATE and _isolated:
                label, action = tr("Zakończ izolację"), UNISOLATE
            b = self._list_button(i)
            b.setText(("%s    %s" % (label, key)) if key else label)
            b.setEnabled(True)
            if not action.startswith("@"):
                b.setEnabled(R.command_state(action)[0])
            if action == ISOLATE:
                b.setEnabled(bool(Gui.Selection.getSelectionEx()))
            b.show()
            self.list_buttons.append((b, label, action))
        for b in self.list_pool[len(entries):]:
            b.hide()

        list_w = max([b.sizeHint().width() for b, *_ in self.list_buttons] + [190])
        list_h = sum(b.sizeHint().height() + 3 for b, *_ in self.list_buttons)
        ring_w, ring_h = 2 * self.RX + 150, 2 * self.RY + 120
        self.resize(max(ring_w, list_w + 20), ring_h + list_h + 8)
        cx, cy = self.width() // 2, ring_h // 2
        region = QtGui.QRegion()

        def add_rounded(geo, r):
            outline = QtGui.QPainterPath()
            outline.addRoundedRect(QtCore.QRectF(geo), r, r)  # maska z zaokrąglonymi rogami
            return region.united(QtGui.QRegion(outline.toFillPolygon().toPolygon()))

        for i, (b, *_rest) in enumerate(self.buttons):
            a = math.radians(-90 + i * 360 / len(self.buttons))
            b.move(int(cx + self.RX * math.cos(a) - b.width() / 2), int(cy + self.RY * math.sin(a) - b.height() / 2))
            region = add_rounded(b.geometry(), 9)
        y = ring_h - 6
        for b, *_rest in self.list_buttons:
            b.resize(list_w, b.sizeHint().height())
            b.move(cx - list_w // 2, y)
            region = add_rounded(b.geometry(), 6)
            y += b.height() + 3
        self.center.move(cx - self.CENTER // 2, cy - self.CENTER // 2)
        center_geo = self.center.geometry()
        region = region.united(QtGui.QRegion(center_geo, QtGui.QRegion.Ellipse))
        if self.translucent:
            # bez maski: KWin rysuje wzdłuż krawędzi maski przezroczystego okna ciemną przerywaną linię;
            # okno i tak jest przezroczyste, a klik w puste miejsce zamyka menu (mousePressEvent)
            self.clearMask()
        else:
            self.setMask(region)
        screen = QtGui.QGuiApplication.screenAt(global_pos) or QtGui.QGuiApplication.primaryScreen()
        geo = screen.availableGeometry()
        x = max(geo.left(), min(global_pos.x() - cx, geo.right() - self.width()))
        y = max(geo.top(), min(global_pos.y() - cy, geo.bottom() - self.height()))
        self.move(x, y)
        self.show()
        self.raise_()

    def choose(self, action):
        self.close()
        if action == FREECAD_MENU:
            QtCore.QTimer.singleShot(0, lambda: _router and _router.freecad_menu(self.viewport, self.pos_in_viewport))
            return
        if action:
            QtCore.QTimer.singleShot(0, lambda: run_action(action))


_menus = {}  # tryb przezroczysty -> okno menu (trwałe; żadnego deleteLater na obiektach z Pythona)


def _show_menu(vp, pos, gpos, context):
    global _menu
    translucent = composited()
    if translucent not in _menus:
        _menus[translucent] = RadialMenu(translucent)
    if _menu is not None and _menu is not _menus[translucent] and _menu.isVisible():
        _menu.close()
    _menu = _menus[translucent]
    _menu.popup_at(gpos, vp, pos, context)


class RightClickRouter(QtCore.QObject):
    """Model: wstrzymuje prawe wciśnięcie (bez ruchu -> okrągłe menu, z ruchem -> nawigacja FreeCAD).
    Szkic: przepuszcza klik do FreeCAD, a jego menu kontekstowe zastępuje okrągłym menu szkicu."""

    def __init__(self):
        super().__init__()
        self.held = None  # (viewport, pozycja, pozycja globalna)
        self.passthrough = False
        self.sketch_armed = None  # (czas, viewport, pozycja, pokazane) – prawy klik w szkicu
        self.replay = None  # (czas, liczba pokazanych menu) – odtwarzanie kliku dla „Menu FreeCAD…”

    def _send(self, vp, etype, pos, buttons):
        ev = QtGui.QMouseEvent(etype, pos, vp.mapToGlobal(pos), QtCore.Qt.RightButton, buttons, QtCore.Qt.NoModifier)
        self.passthrough = True
        try:
            QtWidgets.QApplication.sendEvent(vp, ev)
        finally:
            self.passthrough = False

    def freecad_menu(self, vp, pos):
        """Zwykłe menu kontekstowe FreeCAD: odtworzenie prawego kliku (FreeCAD otwiera menu przy puszczeniu
        przycisku, czasem asynchronicznie – nie dokładamy drugiego sposobu, żeby nie otworzyć menu dwa razy)."""
        if vp is None:
            return
        self.replay = (time.monotonic(), 0)
        self.sketch_armed = None  # to menu ma zostać – nie podmieniamy go okrągłym menu szkicu
        self._send(vp, QtCore.QEvent.MouseButtonPress, pos, QtCore.Qt.RightButton)
        self._send(vp, QtCore.QEvent.MouseButtonRelease, pos, QtCore.Qt.NoButton)

    def _substitute_sketch_menu(self, menu):
        """Menu kontekstowe FreeCAD w szkicu (żadne narzędzie nie jest aktywne) -> okrągłe menu szkicu.
        FreeCAD potrafi po jednym kliknięciu otworzyć dwa menu (szkicu i widoku) – zamykamy każde
        w krótkim oknie czasu, a okrągłe menu pokazujemy raz."""
        t, vp, pos, shown = self.sketch_armed
        QtCore.QTimer.singleShot(0, menu.close)
        if not shown:
            self.sketch_armed = (t, vp, pos, True)
            gpos = QtGui.QCursor.pos()
            QtCore.QTimer.singleShot(0, lambda: _show_menu(vp, pos, gpos, "in_sketch"))

    def _one_menu_only(self, menu):
        """Odtworzone puszczenie przycisku trafia do FreeCAD dwa razy (drugi raz już w pętli pierwszego
        menu), więc FreeCAD otwiera dwa identyczne menu jedno na drugim – drugie zamykamy od razu."""
        t, shown = self.replay
        if time.monotonic() - t > 1.5:
            self.replay = None
            return
        if isinstance(menu.parentWidget(), QtWidgets.QMenu):
            return  # podmenu
        self.replay = (t, shown + 1)
        if shown:
            QtCore.QTimer.singleShot(0, menu.close)

    def eventFilter(self, obj, ev):
        etype = ev.type()
        if etype == QtCore.QEvent.Show and self.replay and isinstance(obj, QtWidgets.QMenu):
            self._one_menu_only(obj)
        if self.passthrough:
            return False
        if etype == QtCore.QEvent.Show and isinstance(obj, QtWidgets.QMenu) and self.sketch_armed:
            if time.monotonic() - self.sketch_armed[0] < 1.5:
                self._substitute_sketch_menu(obj)
            else:
                self.sketch_armed = None
            return False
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
                if _editing_sketch() and params().GetBool("RadialMenu", True):
                    self.sketch_armed = (time.monotonic(), obj, ev.position(), False)  # FreeCAD decyduje
                else:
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
            try:
                context = context_at(vp, pos)
            except Exception as exc:
                App.Console.PrintLog("CadRibbon: kontekst menu: %s\n" % exc)
                context = "none"
            _show_menu(vp, pos, gpos, context)
            return True
        return False


def install():
    global _router
    if _router is None:
        _router = RightClickRouter()
        QtWidgets.QApplication.instance().installEventFilter(_router)
    return _router
