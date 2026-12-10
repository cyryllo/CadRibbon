# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
# Okno „CadRibbon – ustawienia, skróty i informacje”: dostęp (przycisk ?, menu Pomoc – także po
# zmianie workbencha), treść zakładek i działanie ustawień.
import os, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import Gui, QtWidgets, check, ribbon, run, shot, step  # noqa: E402
from freecad.CadRibbon import cadribbon_ui as R  # noqa: E402


def about_action():
    menu = R.help_menu(Gui.getMainWindow())
    found = [a for a in menu.actions() if a.objectName() == "CadRibbonAbout"] if menu else []
    return found[0] if found else None


def dialog():
    from freecad.CadRibbon import cadribbon_about
    return cadribbon_about._dialog


@step(500)
def entry_points():
    check(ribbon().help_btn.isVisible(), "przycisk „?” na wstążce")
    check(about_action() is not None, "pozycja w menu Pomoc")
    ribbon().help_btn.click()


@step(800)
def about_tab():
    d = dialog()
    check(d is not None and d.isVisible(), "przycisk „?” otwiera okno")
    check([d.tabs.tabText(i) for i in range(d.tabs.count())] == ["O dodatku", "Skróty", "Ustawienia", "Układ wstążki"],
          "cztery zakładki")
    html = d.findChild(QtWidgets.QTextBrowser, "CadRibbonAboutText").toPlainText()
    for phrase in ("Po co powstał", "Co oferuje", "Czego nie zmienia", "odinstalować", R.CADRIBBON_VERSION):
        check(phrase in html, "„O dodatku” zawiera: %s" % phrase)
    shot("about")
    d.tabs.setCurrentIndex(1)


@step(600)
def keys_tab():
    d = dialog()
    tables = d.tabs.currentWidget().widget().findChildren(QtWidgets.QTableWidget)
    check(len(tables) == 3, "trzy tabele skrótów (szkic, Part Design, pozostałe)")
    rows = {tables[0].item(r, 0).text(): (tables[0].item(r, 1).text(), tables[0].item(r, 2).text())
            for r in range(tables[0].rowCount())}
    check(sorted(rows) == ["D", "O", "R", "U", "X"], "w szkicu tylko R, D, O, X i U: %s" % sorted(rows))
    check(rows.get("R", ("",))[0] == "Prostokąt", "w szkicu R = Prostokąt: %s" % (rows.get("R"),))
    check("to samo" in rows.get("D", ("", ""))[1], "D – ta sama komenda co w FreeCAD: %s" % (rows.get("D"),))
    shot("keys")
    d.tabs.setCurrentIndex(2)


@step(600)
def settings_tab():
    d = dialog()
    size_before = ribbon().groups[0][0].buttons[0].iconSize().width()
    d.size_combo.setCurrentIndex(d.size_combo.findData(40))
    check(ribbon().groups[0][0].buttons[0].iconSize().width() == 40, "zmiana rozmiaru ikon działa od razu")
    d.size_combo.setCurrentIndex(d.size_combo.findData(size_before))
    d.option_boxes["keys"].setChecked(False)
    check(not R.params().GetBool("FusionKeys", True), "wyłączenie skrótów zapisane")
    check(not d.keys_check.isChecked(), "przełącznik w zakładce Skróty zsynchronizowany")
    d.keys_check.setChecked(True)
    check(R.params().GetBool("FusionKeys", False) and d.option_boxes["keys"].isChecked(), "skróty z powrotem włączone")
    shot("settings")
    d.close()
    Gui.activateWorkbench("SketcherWorkbench")


@step(1000)
def after_workbench_switch():
    check(about_action() is not None, "pozycja w menu Pomoc po zmianie workbencha")
    Gui.activateWorkbench("PartDesignWorkbench")


@step(1000)
def back():
    check(about_action() is not None, "pozycja w menu Pomoc po powrocie do Part Design")
    action = about_action()
    if action is not None:
        action.trigger()
        check(dialog().isVisible(), "menu Pomoc otwiera okno")
        dialog().close()


run()
