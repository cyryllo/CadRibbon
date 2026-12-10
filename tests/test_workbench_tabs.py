# Zakładka bieżącego workbencha (CAM, Draft): pojawia się, jest wybierana, znika po powrocie;
# przebudowa wstążki zachowuje wybraną zakładkę.
import os, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import App, check, ribbon, run, shot, step, tab_texts, visible_native_toolbars  # noqa: E402
import cadribbon_ui as R  # noqa: E402


def choose(workbench):
    r = ribbon()
    r.on_workbench_chosen(r.wb_combo.findData(workbench))


@step(500)
def to_cam():
    App.newDocument("T")
    choose("CAMWorkbench")


@step(1500)
def cam_tab():
    r = ribbon()
    check(len(tab_texts()) == 5 and tab_texts()[4] == "CAM", "doszła zakładka CAM: %s" % tab_texts())
    check(r.tabs.currentIndex() == 4 and r.stack.currentIndex() == 4, "zakładka CAM jest wybrana")
    groups = r.stack.currentWidget().widget().findChildren(R.WorkbenchGroup)
    check(len(groups) >= 3, "zakładka CAM ma grupy z pasków narzędzi (%d)" % len(groups))
    check(visible_native_toolbars() == [], "paski CAM ukryte: %s" % visible_native_toolbars())
    buttons = [b for g in groups for b in g.buttons]
    own = [b for b in buttons if b.own_icon is not None]
    check(len(own) == len(buttons), "CAM: nasze ikony na wszystkich przyciskach (%d z %d)" % (len(own), len(buttons)))
    if own:
        b = own[0]
        key = b.icon().cacheKey()
        act = b.defaultAction()
        act.setEnabled(not act.isEnabled())
        act.setEnabled(not act.isEnabled())
        check(b.icon().cacheKey() == key, "ikona zostaje nasza po zmianie stanu akcji")
    shot("cam")
    choose("AssemblyWorkbench")


@step(1500)
def assembly_tab():
    r = ribbon()
    groups = r.stack.currentWidget().widget().findChildren(R.WorkbenchGroup)
    buttons = [b for g in groups for b in g.buttons]
    own = [b for b in buttons if b.own_icon is not None]
    check(len(buttons) >= 8 and len(own) == len(buttons),
          "złożenia: nasze ikony (%d z %d)" % (len(own), len(buttons)))
    shot("assembly")
    choose("PartDesignWorkbench")


@step(1000)
def back():
    r = ribbon()
    check(r.tabs.count() == 4 and r.tabs.currentIndex() == 0, "po powrocie zakładka CAM znika")
    check(r.stack.count() == 4 and len(r.groups) == 4, "strony wstążki spójne z zakładkami")
    choose("DraftWorkbench")


@step(2500)
def draft_and_rebuild():
    r = ribbon()
    check(r.tabs.currentIndex() == 4, "zakładka Draft wybrana")
    R.params().SetBool("ShowLabels", True)
    r.build_pages()
    check(r.tabs.currentIndex() == 4 and r.stack.currentIndex() == 4, "po przebudowie dalej wybrana zakładka Draft")
    R.params().SetBool("ShowLabels", False)
    r.build_pages()
    choose("PartDesignWorkbench")


@step(1000)
def final():
    check(ribbon().tabs.count() == 4, "na końcu cztery stałe zakładki")


run()
