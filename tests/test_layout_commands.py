# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
# Każda komenda z ribbon_layout.json i szybkiego dostępu istnieje w tej wersji FreeCAD
# (łapie zmiany nazw komend po aktualizacji FreeCAD).
import json, os, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import check, run, step  # noqa: E402


@step(500)
def all_commands_exist():
    from freecad.CadRibbon import cadribbon_ui
    layout = cadribbon_ui.load_layout()
    names = sorted({c["command"] for c in layout["commands"].values()} |
                   {q[1] for q in cadribbon_ui.QUICK_ACCESS if q[1]})
    missing = [n for n in names if cadribbon_ui.ensure_command(n) is None]
    check(not missing, "wszystkie %d komend istnieje; brakujące: %s" % (len(names), missing))
    used = {k for t in layout["tabs"] for g in t["groups"] for k in g["primary"] + g["items"]}
    check(used <= set(layout["commands"]), "układ odwołuje się tylko do zdefiniowanych komend")
    for spec in layout["commands"].values():
        for variant in ("light", "dark"):
            path = os.path.join(cadribbon_ui.HERE, "icons", variant, spec["icon"])
            if not os.path.exists(path):
                check(False, "brak ikony %s" % path)
    # każdy plik ikony musi się wczytać w Qt (zepsuty XML daje pusty przycisk z samym tekstem)
    from PySide import QtGui
    broken = []
    for variant in ("light", "dark"):
        folder = os.path.join(cadribbon_ui.HERE, "icons", variant)
        for name in os.listdir(folder):
            if QtGui.QIcon(os.path.join(folder, name)).pixmap(34, 34).isNull():
                broken.append("%s/%s" % (variant, name))
    check(not broken, "wszystkie ikony wczytują się w Qt; niewczytane: %s" % broken[:10])


@step(500)
def box_without_body():
    import FreeCAD as App
    import FreeCADGui as Gui
    from freecad.CadRibbon import cadribbon_ui
    Gui.activateWorkbench("PartDesignWorkbench")
    for doc in list(App.listDocuments()):
        App.closeDocument(doc)
    check(cadribbon_ui.command_state("PartDesign_CompPrimitiveAdditive#0")[0],
          "Prostopadłościan aktywny nawet bez bryły")
    cadribbon_ui.run_command("PartDesign_CompPrimitiveAdditive#0")
    doc = App.ActiveDocument
    check(doc is not None and any(o.isDerivedFrom("App::Part") for o in doc.Objects),
          "bez bryły najpierw powstaje komponent")
    check(doc is not None and any(o.isDerivedFrom("PartDesign::AdditiveBox") for o in doc.Objects),
          "przycisk Prostopadłościan tworzy prostopadłościan")
    Gui.Control.closeDialog()


@step(800)
def cylinder_button():
    import FreeCAD as App
    import FreeCADGui as Gui
    from freecad.CadRibbon import cadribbon_ui
    cadribbon_ui.run_command("PartDesign_CompPrimitiveAdditive#1")
    check(any(o.isDerivedFrom("PartDesign::AdditiveCylinder") for o in App.ActiveDocument.Objects),
          "przycisk Walec tworzy walec")
    check(len([o for o in App.ActiveDocument.Objects if o.isDerivedFrom("App::Part")]) == 1,
          "drugi przycisk nie zakłada kolejnego komponentu")
    Gui.Control.closeDialog()


@step(800)
def datum_activates_single_body():
    import FreeCAD as App
    import FreeCADGui as Gui
    from freecad.CadRibbon import cadribbon_ui
    doc = App.newDocument("Jedna")
    body = doc.addObject("PartDesign::Body", "Body")  # bryła istnieje, ale nie jest aktywna
    doc.recompute()
    check(Gui.ActiveDocument.ActiveView.getActiveObject("pdbody") is None, "bryła na starcie nieaktywna")
    cadribbon_ui.run_command("PartDesign_Plane")
    check(Gui.ActiveDocument.ActiveView.getActiveObject("pdbody") == body, "jedyna bryła została aktywowana")
    check(any(o.isDerivedFrom("PartDesign::Plane") for o in body.Group), "płaszczyzna pomocnicza w bryle")
    check(not any(o.isDerivedFrom("App::Part") for o in doc.Objects), "bez zbędnego nowego komponentu")
    Gui.Control.closeDialog()


run()
