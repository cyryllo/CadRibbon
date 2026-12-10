# -*- coding: utf-8 -*-
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
"""Komendy dodane przez CadRibbon (tam, gdzie FreeCAD nie ma gotowej)."""

import os

import FreeCAD as App
import FreeCADGui as Gui

from .cadribbon_i18n import tr
from PySide import QtCore, QtGui, QtWidgets

HERE = os.path.dirname(os.path.abspath(__file__))


class ImagePlaneCommand:
    """Wstawia obraz jako płaszczyznę referencyjną (Image::ImagePlane) na płaszczyźnie XY."""

    def GetResources(self):
        return {
            "Pixmap": os.path.join(HERE, "icons", "light", "image.svg"),
            "MenuText": tr("Obraz referencyjny"),
            "ToolTip": tr("Wstawia obraz (PNG, JPG…) jako płaszczyznę do odrysowania. "
                       "Rozmiar: 96 DPI, później można go zmienić we właściwościach."),
        }

    def IsActive(self):
        return True

    def Activated(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(
            Gui.getMainWindow(), tr("Wybierz obraz"), "",
            tr("Obrazy (*.png *.jpg *.jpeg *.bmp *.gif *.svg *.webp);;Wszystkie pliki (*)"))
        if not path:
            return
        doc = App.ActiveDocument or App.newDocument()
        doc.openTransaction(tr("Obraz referencyjny"))
        obj = doc.addObject("Image::ImagePlane", "ImagePlane")
        obj.Label = os.path.splitext(os.path.basename(path))[0]
        obj.ImageFile = path
        img = QtGui.QImage(path)
        if not img.isNull():
            mm_per_px = 25.4 / 96.0
            obj.XSize = img.width() * mm_per_px
            obj.YSize = img.height() * mm_per_px
        doc.commitTransaction()
        doc.recompute()
        Gui.SendMsgToActiveView("ViewFit")


# --------------------------------------------------------------------------- #
# Utwórz szkic: kliknij płaszczyznę lub płaską ścianę w widoku 3D
# --------------------------------------------------------------------------- #
def _active_body():
    view = Gui.ActiveDocument.ActiveView if Gui.ActiveDocument else None
    if view is None:
        return None
    try:
        return view.getActiveObject("pdbody")
    except Exception:
        return None


def _is_sketch_target(sel):
    """Czy zaznaczenie nadaje się na podstawę szkicu (płaszczyzna lub płaska ściana)."""
    obj = sel.Object
    if obj.isDerivedFrom("App::Plane") or obj.isDerivedFrom("PartDesign::Plane"):
        return True
    for sub in sel.SubElementNames:
        name = sub.split(".")[-1]
        if not name.startswith("Face"):
            continue
        try:
            face = obj.getSubObject(sub)
            if face.Surface.__class__.__name__ == "Plane" or (hasattr(face, "isPlanar") and face.isPlanar()):
                return True
        except Exception:
            pass
    return False


ISO_ROTATION = (0.424708, 0.17592, 0.339851, 0.820473)  # widok izometryczny FreeCAD

# płaszczyzna: (rola obiektu Origin, podpis, kolor osi normalnej, wierzchołki kwadratu w jednostkach S)
OVERLAY_PLANES = (
    ("XY_Plane", "XY", (0.27, 0.52, 0.95), ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0))),
    ("XZ_Plane", "XZ", (0.30, 0.78, 0.40), ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))),
    ("YZ_Plane", "YZ", (0.92, 0.36, 0.36), ((0, 0, 0), (0, 1, 0), (0, 1, 1), (0, 0, 1))),
)


class _PlaneOverlay:
    """Duże, półprzezroczyste płaszczyzny XY/XZ/YZ rysowane w scenie na czas wyboru.
    W odróżnieniu od płaszczyzn bazowych FreeCAD mają rozmiar w milimetrach,
    więc normalnie się przybliżają, oddalają i obracają razem z widokiem."""

    def __init__(self, view, size, on_pick):
        from pivy import coin
        self.coin = coin
        self.view = view
        self.on_pick = on_pick
        self.hovered = None
        self.parts = {}
        self.root = coin.SoSeparator()
        self.root.setName("CadRibbonPlanes")
        light = coin.SoLightModel()
        light.model = coin.SoLightModel.BASE_COLOR
        self.root.addChild(light)
        for role, label, color, quad in OVERLAY_PLANES:
            sep = coin.SoSeparator()
            sep.setName("CadRibbon_" + role)
            mat = coin.SoMaterial()
            mat.diffuseColor.setValue(*color)
            mat.transparency.setValue(0.72)
            coords = coin.SoCoordinate3()
            pts = [(x * size, y * size, z * size) for x, y, z in quad]
            coords.point.setValues(0, 4, pts)
            face = coin.SoFaceSet()
            face.numVertices.setValue(4)
            edge_mat = coin.SoMaterial()
            edge_mat.diffuseColor.setValue(*color)
            style = coin.SoDrawStyle()
            style.lineWidth.setValue(2)
            outline = coin.SoLineSet()
            coords_line = coin.SoCoordinate3()
            coords_line.point.setValues(0, 5, pts + [pts[0]])
            outline.numVertices.setValue(5)
            text_pos = coin.SoTranslation()
            cx = sum(p[0] for p in pts) / 4.0
            cy = sum(p[1] for p in pts) / 4.0
            cz = sum(p[2] for p in pts) / 4.0
            text_pos.translation.setValue(cx, cy, cz)
            font = coin.SoFont()
            font.size.setValue(18)
            text = coin.SoText2()
            text.string.setValue(label)
            text.justification = coin.SoText2.CENTER
            text_mat = coin.SoMaterial()
            from . import cadribbon_ui
            text_mat.diffuseColor.setValue(*((0.95, 0.96, 0.98) if cadribbon_ui.is_dark() else (0.13, 0.18, 0.25)))
            for node in (mat, coords, face, edge_mat, style, coords_line, outline, text_pos, text_mat, font, text):
                sep.addChild(node)
            self.root.addChild(sep)
            self.parts[role] = mat
        view.getSceneGraph().addChild(self.root)
        self.cb_click = view.addEventCallbackPivy(coin.SoMouseButtonEvent.getClassTypeId(), self._click)
        self.cb_move = view.addEventCallbackPivy(coin.SoLocation2Event.getClassTypeId(), self._move)

    def _pick(self, cb):
        """Rola płaszczyzny pod kursorem albo None (także gdy kursor jest nad modelem)."""
        coin = self.coin
        ev = cb.getEvent()
        pos = ev.getPosition()
        try:
            info = self.view.getObjectInfo((pos[0], pos[1]))
        except Exception:
            info = None
        if info and info.get("Object"):
            obj = App.ActiveDocument.getObject(info["Object"]) if App.ActiveDocument else None
            if obj is not None and not obj.isDerivedFrom("App::Origin"):
                return None  # nad ścianą modelu – zaznaczenie obsłuży FreeCAD
        action = coin.SoRayPickAction(cb.getAction().getViewportRegion())
        action.setPoint(pos)
        action.setRadius(3)
        action.apply(self.root)
        picked = action.getPickedPoint()
        if picked is None:
            return None
        path = picked.getPath()
        for i in range(path.getLength()):
            name = path.getNode(i).getName().getString()
            if name.startswith("CadRibbon_"):
                return name[len("CadRibbon_"):]
        return None

    def _move(self, cb):
        role = self._pick(cb)
        if role == self.hovered:
            return
        if self.hovered in self.parts:
            self.parts[self.hovered].transparency.setValue(0.72)
        if role in self.parts:
            self.parts[role].transparency.setValue(0.35)
        self.hovered = role

    def _click(self, cb):
        coin = self.coin
        ev = cb.getEvent()
        if ev.getButton() != coin.SoMouseButtonEvent.BUTTON1 or ev.getState() != coin.SoButtonEvent.DOWN:
            return
        # podświetlona płaszczyzna = to, co wybierze klik (gdyby zdarzenie ruchu się zgubiło)
        role = self._pick(cb) or self.hovered
        if role:
            cb.setHandled()
            QtCore.QTimer.singleShot(0, lambda: self.on_pick(role))

    def remove(self):
        coin = self.coin
        try:
            self.view.removeEventCallbackPivy(coin.SoMouseButtonEvent.getClassTypeId(), self.cb_click)
            self.view.removeEventCallbackPivy(coin.SoLocation2Event.getClassTypeId(), self.cb_move)
        except Exception:
            pass
        try:
            self.view.getSceneGraph().removeChild(self.root)
        except Exception:
            pass


def _overlay_size(body):
    """Rozmiar płaszczyzn: 60 mm dla pustej bryły, inaczej ok. 1,5× model
    (body=None: wszystkie bryły w dokumencie)."""
    bodies = [body] if body is not None else [
        o for o in App.ActiveDocument.Objects if o.isDerivedFrom("PartDesign::Body")]
    size = 0.0
    for b in bodies:
        try:
            if not b.Shape.isNull():
                bb = b.Shape.BoundBox
                # płaszczyzny wystają poza model, żeby dało się w nie kliknąć obok niego
                size = max(size, 1.5 * bb.XMax, 1.5 * bb.YMax, 1.5 * bb.ZMax, 0.75 * bb.DiagonalLength, 20.0)
        except Exception:
            pass
    return size or 60.0


def _owner_body(obj):
    """Bryła PartDesign, do której należy obiekt (cecha, płaszczyzna bazowa…), albo None."""
    if obj is None:
        return None
    if obj.isDerivedFrom("PartDesign::Body"):
        return obj
    try:
        group = obj.getParentGeoFeatureGroup()
    except Exception:
        group = None
    return group if group is not None and group.isDerivedFrom("PartDesign::Body") else None


def _activate_body(body):
    """Aktywuje bryłę i jej komponent (Część), jak dwuklik w drzewie."""
    view = Gui.ActiveDocument.ActiveView
    try:
        part = body.getParentGeoFeatureGroup()
        if part is not None and part.isDerivedFrom("App::Part"):
            view.setActiveObject("part", part)
    except Exception:
        pass
    view.setActiveObject("pdbody", body)


def _sketch_on(target):
    """Szkic na wskazanej płaszczyźnie lub ścianie; ściana innego komponentu aktywuje jego bryłę
    (bez tego FreeCAD odmawia: obiekt musi należeć do aktywnej bryły)."""
    owner = _owner_body(target.Object)
    if owner is not None and owner != _active_body():
        _activate_body(owner)
    Gui.Selection.clearSelection()
    if target.SubElementNames:
        Gui.Selection.addSelection(target.Object, target.SubElementNames[-1])
    else:
        Gui.Selection.addSelection(target.Object)
    Gui.runCommand("PartDesign_NewSketch", 0)


def _frame_isometric(view, size):
    """Widok izometryczny z płaszczyznami w kadrze. Bez animacji i bez fitAll
    (ten nie widzi nakładki), więc kamerę ustawiamy sami."""
    from pivy import coin
    cam = view.getCameraNode()
    rot = coin.SbRotation(*ISO_ROTATION)
    cam.orientation.setValue(rot)
    d = rot.multVec(coin.SbVec3f(0, 0, -1))
    target = size * 0.4
    dist = size * 10.0
    cam.position.setValue(target - d[0] * dist, target - d[1] * dist, target - d[2] * dist)
    cam.focalDistance.setValue(dist)
    if hasattr(cam, "height"):
        cam.height.setValue(size * 7.4)  # płaszczyzny ok. ćwierć widoku (decyzja użytkownika: 2x dalej niż 3.7)


class _PlanePicker:
    """Pokazuje płaszczyzny w widoku 3D i czeka na kliknięcie; potem tworzy szkic."""

    active = None

    def __init__(self, body):
        self.body = body  # None: kilka brył, żadna aktywna – płaszczyzna = nowy komponent
        self.done = False
        self.origin = getattr(body, "Origin", None)
        view = Gui.ActiveDocument.ActiveView
        size = _overlay_size(body)
        self.overlay = _PlaneOverlay(view, size, self.choose_plane)
        if body is not None and body.Shape.isNull():  # pusta bryła: płaszczyzny w kadrze, jak w Fusion
            try:
                _frame_isometric(view, size)
            except Exception as exc:
                App.Console.PrintLog("CadRibbon: kadrowanie: %s\n" % exc)
        self.hint = self._make_hint()
        Gui.Selection.clearSelection()
        Gui.Selection.addObserver(self)
        QtWidgets.QApplication.instance().installEventFilter(self._filter())
        _PlanePicker.active = self

    def choose_plane(self, role):
        if self.done:
            return
        if self.origin is None:  # żadna bryła nie była aktywna: płaszczyzna zaczyna nowy komponent
            Gui.runCommand("CadRibbon_NewComponent", 0)
            self.body = _active_body()
            self.origin = getattr(self.body, "Origin", None)
            if self.origin is None:
                return
        plane = None
        for o in self.origin.OriginFeatures:
            if o.isDerivedFrom("App::Plane") and (getattr(o, "Role", "") == role or o.Name.startswith(role)):
                plane = o
                break
        if plane is None:
            return
        self.finish()
        Gui.Selection.clearSelection()
        Gui.Selection.addSelection(plane)
        Gui.runCommand("PartDesign_NewSketch", 0)

    def _make_hint(self):
        mw = Gui.getMainWindow()
        area = mw.centralWidget()
        text = (tr("Kliknij płaszczyznę lub płaską ścianę, na której ma powstać szkic  ·  Esc – anuluj")
                if self.body is not None else
                tr("Kliknij płaską ścianę komponentu albo płaszczyznę (nowy komponent)  ·  Esc – anuluj"))
        label = QtWidgets.QLabel(text, area)
        label.setStyleSheet("QLabel { background: rgba(31,111,209,0.92); color: white; border-radius: 6px;"
                            " padding: 7px 14px; font-weight: 600; }")
        label.adjustSize()
        label.move(max(10, (area.width() - label.width()) // 2), 14)
        label.show()
        label.raise_()
        mw.statusBar().showMessage(tr("Wybierz płaszczyznę szkicu (Esc – anuluj)"))
        return label

    def _filter(self):
        picker = self

        class EscFilter(QtCore.QObject):
            def eventFilter(self, obj, ev):
                if ev.type() == QtCore.QEvent.KeyPress and ev.key() == QtCore.Qt.Key_Escape:
                    QtCore.QTimer.singleShot(0, picker.cancel)
                    return True
                return False

        self.esc = EscFilter()
        return self.esc

    # obserwator zaznaczenia FreeCAD
    def addSelection(self, doc, obj, sub, pnt):
        QtCore.QTimer.singleShot(0, self.check)

    def setSelection(self, doc):
        QtCore.QTimer.singleShot(0, self.check)

    def check(self):
        if self.done:
            return
        sel = Gui.Selection.getSelectionEx()
        if sel and _is_sketch_target(sel[-1]):
            target = sel[-1]
            self.finish()
            _sketch_on(target)
        elif sel:
            Gui.Selection.clearSelection()  # oś, krawędź itp. – czekamy dalej

    def finish(self):
        if self.done:
            return
        self.done = True
        _PlanePicker.active = None
        try:
            Gui.Selection.removeObserver(self)
        except Exception:
            pass
        QtWidgets.QApplication.instance().removeEventFilter(self.esc)
        self.overlay.remove()
        self.hint.deleteLater()
        Gui.getMainWindow().statusBar().clearMessage()

    def cancel(self):
        self.finish()
        Gui.Selection.clearSelection()


class NewSketchCommand:
    """Szkic jak w nowoczesnych CAD-ach: bez okna z listą, wybór płaszczyzny w widoku 3D."""

    def GetResources(self):
        return {
            "Pixmap": os.path.join(HERE, "icons", "light", "sketch.svg"),
            "MenuText": tr("Utwórz szkic"),
            "ToolTip": tr("Kliknij płaszczyznę lub płaską ścianę w widoku 3D, aby na niej narysować szkic. "
                       "Jeśli coś jest już zaznaczone, szkic powstaje od razu."),
        }

    def IsActive(self):
        return True

    def Activated(self):
        if _PlanePicker.active is not None:  # drugie kliknięcie = anuluj
            _PlanePicker.active.cancel()
            return
        if App.ActiveDocument is None:
            App.newDocument()
        sel = Gui.Selection.getSelectionEx()
        if sel and _is_sketch_target(sel[-1]):  # gotowe zaznaczenie: szkic od razu
            _sketch_on(sel[-1])
            return
        body = _active_body()
        if body is None:
            bodies = [o for o in App.ActiveDocument.Objects if o.isDerivedFrom("PartDesign::Body")]
            if not bodies:
                Gui.runCommand("CadRibbon_NewComponent", 0)
                body = _active_body()
            elif len(bodies) == 1:
                _activate_body(bodies[0])
                body = bodies[0]
        _PlanePicker(body)  # body=None: kilka brył bez aktywnej


# --------------------------------------------------------------------------- #
# Nowy komponent: Część (App::Part) z bryłą w środku, jak „New Component” w Fusion
# --------------------------------------------------------------------------- #
class NewComponentCommand:
    def GetResources(self):
        return {
            "Pixmap": os.path.join(HERE, "icons", "light", "component_new.svg"),
            "MenuText": tr("Nowy komponent"),
            "ToolTip": tr("Tworzy komponent: Część (App::Part) z bryłą w środku, i ustawia go jako aktywny. "
                       "Kolejne szkice i operacje trafiają do tego komponentu."),
        }

    def IsActive(self):
        return True

    def Activated(self):
        doc = App.ActiveDocument or App.newDocument()
        Gui.Selection.clearSelection()  # zaznaczenie nie może trafić do nowej bryły jako baza
        number = 1 + sum(1 for o in doc.Objects if o.isDerivedFrom("App::Part"))
        doc.openTransaction(tr("Nowy komponent"))
        part = doc.addObject("App::Part", "Part")
        part.Label = tr("Komponent%d") % number
        body = doc.addObject("PartDesign::Body", "Body")
        part.addObject(body)
        doc.commitTransaction()
        doc.recompute()
        view = Gui.ActiveDocument.ActiveView
        view.setActiveObject("part", part)
        view.setActiveObject("pdbody", body)


def register():
    if Gui.Command.get("CadRibbon_NewComponent") is None:
        Gui.addCommand("CadRibbon_NewComponent", NewComponentCommand())
    if Gui.Command.get("CadRibbon_ImagePlane") is None:
        Gui.addCommand("CadRibbon_ImagePlane", ImagePlaneCommand())
    if Gui.Command.get("CadRibbon_NewSketch") is None:
        Gui.addCommand("CadRibbon_NewSketch", NewSketchCommand())
