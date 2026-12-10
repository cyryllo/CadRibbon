# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
# „Nowy komponent”: Część z bryłą, aktywna; szkice trafiają do właściwego komponentu;
# zaznaczenie nie staje się bazą nowej bryły; „Nowa bryła” dodaje bryłę do aktywnego komponentu.
import os, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import App, Gui, check, click_3d, objects, run, step  # noqa: E402
from freecad.CadRibbon import cadribbon_ui as R  # noqa: E402


def active(kind):
    return Gui.ActiveDocument.ActiveView.getActiveObject(kind)


@step(500)
def first_component():
    R.run_command("CadRibbon_NewComponent")
    parts, bodies = objects("App::Part"), objects("PartDesign::Body")
    check(len(parts) == 1 and len(bodies) == 1, "komponent = Część + bryła")
    check(bodies[0].InList == [parts[0]], "bryła jest w Części")
    check(parts[0].Label == "Komponent1", "nazwa Komponent1")
    check(active("part") == parts[0] and active("pdbody") == bodies[0], "komponent jest aktywny")
    R.run_command("CadRibbon_NewSketch")


@step(1200)
def sketch_first():
    click_3d(App.Vector(45, 45, 0))


@step(1500)
def second_component():
    body = App.ActiveDocument.getObject("Body")
    check(len(body.Group) and objects("Sketcher::SketchObject")[0] in body.Group, "szkic trafił do Komponent1")
    Gui.ActiveDocument.resetEdit()
    Gui.Selection.addSelection(body)  # zaznaczenie nie może zostać bazą nowej bryły
    R.run_command("CadRibbon_NewComponent")
    parts = objects("App::Part")
    check(len(parts) == 2 and parts[1].Label == "Komponent2", "drugi komponent")
    body2 = active("pdbody")
    check(body2 is not None and body2.InList == [parts[1]], "aktywna jest bryła drugiego komponentu")
    check(body2 is not None and body2.BaseFeature is None, "zaznaczenie nie zostało bazą nowej bryły")
    check(parts[1].InList == [], "drugi komponent nie jest zagnieżdżony w pierwszym")
    R.run_command("CadRibbon_NewSketch")


@step(1200)
def sketch_second():
    click_3d(App.Vector(45, 0, 45))


@step(1500)
def check_second_sketch():
    body2 = active("pdbody")
    sketches = [s for s in objects("Sketcher::SketchObject") if s in body2.Group]
    check(len(sketches) == 1, "szkic trafił do Komponent2")
    Gui.ActiveDocument.resetEdit()


@step(1000)
def new_body():
    part = objects("App::Part")[1]
    before = [o for o in part.Group if o.isDerivedFrom("PartDesign::Body")]
    Gui.Selection.clearSelection()
    R.run_command("PartDesign_Body")  # przycisk „Nowa bryła”
    after = [o for o in part.Group if o.isDerivedFrom("PartDesign::Body")]
    check(len(after) == len(before) + 1, "„Nowa bryła” dodaje bryłę do aktywnego komponentu (%d -> %d)"
          % (len(before), len(after)))
    check(active("pdbody") in after and active("pdbody") not in before, "nowa bryła jest aktywna")
    first = R._ribbon.layout_data["tabs"][0]["groups"][0]["primary"][:2]
    check(first == ["body", "component"], "„Nowa bryła” przed „Nowy komponent” na wstążce: %s" % first)


run()
