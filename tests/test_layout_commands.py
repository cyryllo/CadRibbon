# Każda komenda z ribbon_layout.json i szybkiego dostępu istnieje w tej wersji FreeCAD
# (łapie zmiany nazw komend po aktualizacji FreeCAD).
import json, os, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import check, run, step  # noqa: E402


@step(500)
def all_commands_exist():
    import cadribbon_ui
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


@step(500)
def box_button():
    import FreeCAD as App
    import FreeCADGui as Gui
    import cadribbon_ui
    Gui.activateWorkbench("PartDesignWorkbench")
    cadribbon_ui.run_command("CadRibbon_NewComponent")
    cadribbon_ui.run_command("PartDesign_CompPrimitiveAdditive#0")
    check(any(o.isDerivedFrom("PartDesign::AdditiveBox") for o in App.ActiveDocument.Objects),
          "przycisk Prostopadłościan tworzy prostopadłościan")
    Gui.Control.closeDialog()


@step(800)
def cylinder_button():
    import FreeCAD as App
    import FreeCADGui as Gui
    import cadribbon_ui
    cadribbon_ui.run_command("PartDesign_CompPrimitiveAdditive#1")
    check(any(o.isDerivedFrom("PartDesign::AdditiveCylinder") for o in App.ActiveDocument.Objects),
          "przycisk Walec tworzy walec")
    Gui.Control.closeDialog()


run()
