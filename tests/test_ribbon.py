# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
# Wstążka: instalacja, ukryte paski, automatyczna zakładka SZKIC, ciche ładowanie złożeń.
import os, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import App, Gui, check, objects, ribbon, run, shot, step, tab_texts, visible_native_toolbars  # noqa: E402
import Part  # noqa: E402


@step(500)
def installed():
    r = ribbon()
    check(r.toolbar.isVisible(), "pasek wstążki jest widoczny")
    check(tab_texts()[:4] == ["BRYŁA", "SZKIC", "POWIERZCHNIA", "NARZĘDZIA"], "zakładki: %s" % tab_texts())
    check(len(r.quick) == 6, "szybki dostęp ma 6 przycisków")
    from freecad.CadRibbon import cadribbon_ui
    sizes = {b.iconSize().width() for page in r.groups for g in page for b in g.buttons}
    check(sizes == {cadribbon_ui.DEFAULT_ICON_SIZE}, "ikony wstążki mają domyślny rozmiar: %s" % sizes)
    check(r.quick[0].iconSize().width() == cadribbon_ui.QUICK_ICON_SIZE, "ikony szybkiego dostępu w rozmiarze domyślnym")
    menu = r.groups[0][0].menu
    menu.ensurePolished()
    menu.adjustSize()
    row = menu.actionGeometry(menu.actions()[0]).height()
    check(row >= cadribbon_ui.menu_icon_size(), "lista rozwijana mieści ikonę %d px (wiersz %d px)"
          % (cadribbon_ui.menu_icon_size(), row))
    check(visible_native_toolbars() == [], "klasyczne paski ukryte: %s" % visible_native_toolbars())
    shot("start")


@step(500)
def enter_sketch():
    doc = App.newDocument("T")
    body = doc.addObject("PartDesign::Body", "Body")
    sk = body.newObject("Sketcher::SketchObject", "Sketch")
    sk.AttachmentSupport = [(body.Origin.OriginFeatures[3], "")]
    sk.MapMode = "FlatFace"
    pts = [App.Vector(0, 0, 0), App.Vector(40, 0, 0), App.Vector(40, 20, 0), App.Vector(0, 20, 0)]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        sk.addGeometry(Part.LineSegment(a, b))
    doc.recompute()
    Gui.ActiveDocument.setEdit(sk.Name)


@step(1500)
def in_sketch():
    r = ribbon()
    check(r.tabs.currentIndex() == r.tab_index("sketch"), "w edycji szkicu aktywna jest zakładka SZKIC")
    check(visible_native_toolbars() == [], "paski Sketchera ukryte: %s" % visible_native_toolbars())
    shot("sketch")
    Gui.ActiveDocument.resetEdit()
    App.ActiveDocument.recompute()


@step(1200)
def left_sketch():
    check(ribbon().tabs.currentIndex() == 0, "po wyjściu ze szkicu wraca zakładka BRYŁA")
    from freecad.CadRibbon import cadribbon_ui
    cadribbon_ui.run_command("Assembly_CreateAssembly")


@step(1500)
def assembly_loaded_silently():
    r = ribbon()
    check(Gui.activeWorkbench().name() == "AssemblyWorkbench", "złożenia doładowane przez przycisk wstążki")
    check(len(objects("Assembly::AssemblyObject")) == 1, "utworzono złożenie")
    check(r.tabs.count() == 5 and r.tabs.currentIndex() == 0,
          "doszła zakładka złożeń, ale widok został na BRYŁA: %s / %d" % (tab_texts(), r.tabs.currentIndex()))
    check(visible_native_toolbars() == [], "paski złożeń ukryte: %s" % visible_native_toolbars())
    Gui.activateWorkbench("PartDesignWorkbench")


@step(1200)
def back_to_partdesign():
    check(ribbon().tabs.count() == 4, "po powrocie do Part Design zakładka złożeń znika")
    check(visible_native_toolbars() == [], "paski nadal ukryte")
    from freecad.CadRibbon import cadribbon_ui
    hidden = set(cadribbon_ui.params().GetString("HiddenToolbars", "").split(";"))
    check({"File", "Part Design Modeling Features"} <= hidden,
          "dodatek pamięta ukrywane paski: %s" % sorted(hidden))
    # naprawa przy starcie: pasek zapisany jako ukryty wraca do „widoczny”
    tb = App.ParamGet(cadribbon_ui.TOOLBAR_PARAMS)
    tb.SetBool("File", False)
    cadribbon_ui.repair_toolbar_params()
    check(tb.GetBool("File", False), "naprawa przy starcie przywraca zapis „widoczny”")


run()
