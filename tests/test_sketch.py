# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
# „Utwórz szkic”: nakładka płaszczyzn w 3D (przybliżanie, podświetlenie, klik myszą),
# szkic na ścianie bryły, anulowanie klawiszem Esc.
import os, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import App, Gui, QtCore, check, click_3d, mouse, objects, press_key, run, shot, step  # noqa: E402
from freecad.CadRibbon import cadribbon_commands as C  # noqa: E402
from freecad.CadRibbon import cadribbon_ui as R  # noqa: E402

state = {}


def projected_length(a, b):
    pa = Gui.ActiveDocument.ActiveView.getPointOnViewport(a)
    pb = Gui.ActiveDocument.ActiveView.getPointOnViewport(b)
    return ((pa[0] - pb[0]) ** 2 + (pa[1] - pb[1]) ** 2) ** 0.5


@step(500)
def start_without_document():
    check(App.ActiveDocument is None, "start bez dokumentu")
    R.run_command("CadRibbon_NewSketch")


@step(1200)
def picker_shown():
    check(App.ActiveDocument is not None, "dokument utworzony automatycznie")
    check(len(objects("PartDesign::Body")) == 1, "bryła utworzona automatycznie")
    picker = C._PlanePicker.active
    check(picker is not None, "wybór płaszczyzny aktywny")
    state["root"] = picker.overlay.root
    sg = Gui.ActiveDocument.ActiveView.getSceneGraph()
    check(sg.findChild(state["root"]) >= 0, "nakładka płaszczyzn jest w scenie")
    shot("planes")
    # płaszczyzny mają rozmiar w mm: 2x przybliżenie = 2x dłuższe na ekranie
    cam = Gui.ActiveDocument.ActiveView.getCameraNode()
    before = projected_length(App.Vector(0, 0, 0), App.Vector(60, 0, 0))
    cam.height.setValue(cam.height.getValue() / 2)
    after = projected_length(App.Vector(0, 0, 0), App.Vector(60, 0, 0))
    cam.height.setValue(cam.height.getValue() * 2)
    check(1.8 < after / before < 2.2, "płaszczyzny skalują się z przybliżeniem (%.0f -> %.0f px)" % (before, after))


@step(600)
def hover():
    # kilka ruchów, jak prawdziwa mysz (pojedyncze zdarzenie tuż po zmianie kamery bywa gubione)
    for dz in (43, 44, 45):
        mouse("move", App.Vector(45, 0, dz))


@step(500)
def hover_highlight():
    check(C._PlanePicker.active.overlay.hovered == "XZ_Plane", "najechanie podświetla płaszczyznę XZ")
    for dy in (43, 44):
        mouse("move", App.Vector(45, dy, 0))


@step(400)
def click_xy():
    click_3d(App.Vector(45, 45, 0))


@step(1500)
def sketch_on_xy():
    sketches = objects("Sketcher::SketchObject")
    check(len(sketches) == 1, "kliknięcie utworzyło szkic")
    sk = sketches[0]
    check(sk.InList and sk.InList[0].isDerivedFrom("PartDesign::Body"), "szkic jest w bryle")
    support = sk.AttachmentSupport[0] if sk.AttachmentSupport else (None, ())
    names = [support[0].Name if support[0] else ""] + list(support[1])
    check(any(n.startswith("XY_Plane") for n in names), "szkic leży na płaszczyźnie XY: %s" % names)
    vp = Gui.ActiveDocument.getInEdit()
    check(vp is not None and vp.Object == sk, "szkic otwarty do edycji")
    view_dir = Gui.ActiveDocument.ActiveView.getViewDirection()
    check(abs(view_dir.normalize().z) > 0.99, "widok prostopadły do szkicu na XY: %s" % view_dir)
    check(C._PlanePicker.active is None, "wybór płaszczyzny zakończony")
    sg = Gui.ActiveDocument.ActiveView.getSceneGraph()
    check(sg.findChild(state["root"]) < 0, "nakładka usunięta ze sceny")
    Gui.ActiveDocument.resetEdit()
    body = objects("PartDesign::Body")[0]
    body.newObject("PartDesign::AdditiveBox", "Box")
    App.ActiveDocument.recompute()


@step(800)
def sketch_on_face():
    R.run_command("CadRibbon_NewSketch")
    Gui.Selection.addSelection(App.ActiveDocument.Name, "Box", "Face6")


@step(1500)
def face_sketch_created():
    sk = [s for s in objects("Sketcher::SketchObject") if s.Name != "Sketch"]
    check(len(sk) == 1 and sk[0].AttachmentSupport[0][0].Name == "Box"
          and sk[0].AttachmentSupport[0][1] == ("Face6",), "szkic na ścianie Face6 prostopadłościanu")
    Gui.ActiveDocument.resetEdit()


@step(800)
def escape_cancels():
    state["count"] = len(objects("Sketcher::SketchObject"))
    R.run_command("CadRibbon_NewSketch")
    check(C._PlanePicker.active is not None, "wybór płaszczyzny ponownie aktywny")
    press_key(QtCore.Qt.Key_Escape)


@step(800)
def after_escape():
    check(C._PlanePicker.active is None, "Esc anuluje wybór płaszczyzny")
    check(len(objects("Sketcher::SketchObject")) == state["count"], "Esc nie tworzy szkicu")


run()
