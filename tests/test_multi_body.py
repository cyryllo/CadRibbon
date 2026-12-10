# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
# Kilka brył/komponentów: szkic na ścianie innego komponentu aktywuje jego bryłę;
# bez aktywnej bryły płaszczyzny są dostępne, a klik w płaszczyznę zakłada nowy komponent.
import os, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import App, Gui, check, click_3d, objects, run, step  # noqa: E402
from freecad.CadRibbon import cadribbon_commands as C  # noqa: E402
from freecad.CadRibbon import cadribbon_ui as R  # noqa: E402

state = {}


def active_body():
    return Gui.ActiveDocument.ActiveView.getActiveObject("pdbody")


def sketches_in(body):
    return [o for o in body.Group if o.isDerivedFrom("Sketcher::SketchObject")]


@step(500)
def two_components():
    for _ in range(2):
        R.run_command("CadRibbon_NewComponent")
        R.run_command("PartDesign_CompPrimitiveAdditive#0")
        Gui.Control.closeDialog()
    App.ActiveDocument.recompute()
    boxes = objects("PartDesign::AdditiveBox")
    check(len(objects("App::Part")) == 2 and len(boxes) == 2, "dwa komponenty z prostopadłościanami")
    check(active_body() == App.ActiveDocument.getObject("Body001"), "aktywny jest drugi komponent")
    # ściana pierwszego komponentu, gdy aktywny jest drugi
    R.run_command("CadRibbon_NewSketch")
    Gui.Selection.addSelection(App.ActiveDocument.Name, boxes[0].Name, "Face6")


@step(1500)
def face_of_other_component():
    body = App.ActiveDocument.getObject("Body")
    check(not Gui.Control.activeDialog() or Gui.ActiveDocument.getInEdit() is not None,
          "bez okna z błędem / wyborem kopii")
    check(active_body() == body, "klik w ścianę aktywował bryłę pierwszego komponentu")
    check(len(sketches_in(body)) == 1, "szkic powstał w pierwszym komponencie")
    Gui.ActiveDocument.resetEdit()
    Gui.ActiveDocument.ActiveView.setActiveObject("pdbody", None)
    Gui.ActiveDocument.ActiveView.setActiveObject("part", None)


@step(800)
def no_active_body_face():
    check(active_body() is None, "żadna bryła nie jest aktywna")
    R.run_command("CadRibbon_NewSketch")
    check(C._PlanePicker.active is not None, "płaszczyzny zamiast okna z listą")
    check(not Gui.Control.activeDialog(), "FreeCAD nie otworzył okna wyboru")
    boxes = objects("PartDesign::AdditiveBox")
    Gui.Selection.addSelection(App.ActiveDocument.Name, boxes[1].Name, "Face6")


@step(1500)
def face_without_active():
    body2 = App.ActiveDocument.getObject("Body001")
    check(active_body() == body2, "ściana drugiego komponentu aktywowała jego bryłę")
    check(len(sketches_in(body2)) == 1, "szkic powstał w drugim komponencie")
    Gui.ActiveDocument.resetEdit()
    Gui.ActiveDocument.ActiveView.setActiveObject("pdbody", None)
    Gui.ActiveDocument.ActiveView.setActiveObject("part", None)


@step(800)
def plane_without_active():
    R.run_command("CadRibbon_NewSketch")
    picker = C._PlanePicker.active
    check(picker is not None and picker.body is None, "wybór płaszczyzny bez bryły")
    # płaszczyzna YZ obok prostopadłościanów (x=0; y, z poza bryłami 10 mm)
    state["size"] = C._overlay_size(None)
    C._frame_isometric(Gui.ActiveDocument.ActiveView, state["size"])  # widok jak u użytkownika


@step(600)
def click_plane():
    size = state["size"]
    check(size >= 15, "płaszczyzny większe od modelu (%.0f mm)" % size)
    click_3d(App.Vector(0, size * 0.85, size * 0.85))



@step(1500)
def new_component_from_plane():
    parts = objects("App::Part")
    check(len(parts) == 3, "płaszczyzna bez aktywnej bryły założyła nowy komponent (%d)" % len(parts))
    body = active_body()
    check(body is not None and body.InList and body.InList[0] == parts[-1], "aktywna bryła nowego komponentu")
    check(body is not None and len(sketches_in(body)) == 1, "szkic w nowym komponencie")
    Gui.ActiveDocument.resetEdit()


run()
