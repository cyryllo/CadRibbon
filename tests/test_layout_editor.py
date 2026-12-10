# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
# Edytor układu wstążki (zakładka „Układ wstążki”): dodanie dowolnej komendy FreeCAD, kolejność,
# przycisk/tylko lista, usunięcie, nowa grupa, zmiana nazwy, zapis do pliku użytkownika, przywrócenie.
import json, os, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import check, ribbon, run, shot, step  # noqa: E402
from freecad.CadRibbon import cadribbon_ui as R  # noqa: E402

state = {}


def editor():
    from freecad.CadRibbon import cadribbon_about
    return cadribbon_about._dialog.layout_editor


def first_group_commands():
    return [b.command for b in ribbon().groups[0][0].buttons]


def first_group_menu():
    return [spec["command"] for _a, spec in ribbon().groups[0][0].entries]


@step(500)
def open_editor():
    check(not os.path.exists(R.user_layout_path()), "na starcie brak układu użytkownika")
    ribbon().open_about(3)
    from freecad.CadRibbon import cadribbon_search as SR
    entry = [e for e in SR.build_index() if e["command"] == "Std_ViewFitAll"]
    check(len(entry) == 1, "komenda FreeCAD spoza wstążki jest w wyszukiwarce")
    state["entry"] = entry[0]
    editor().add_command(("group", 0, 0), entry[0])


@step(600)
def added():
    check("Std_ViewFitAll" in first_group_commands(), "dodana komenda ma przycisk na wstążce")
    check(os.path.exists(R.user_layout_path()), "układ zapisany w pliku użytkownika")
    btn = [b for b in ribbon().groups[0][0].buttons if b.command == "Std_ViewFitAll"]
    check(btn and not btn[0].icon().isNull(), "komenda spoza zestawu ma ikonę FreeCAD")
    shot("added")
    ed = editor()
    ed._select(("cmd", 0, 0, "user_Std_ViewFitAll"))
    ed.do_up()


@step(600)
def moved():
    items = json.load(open(R.user_layout_path()))["tabs"][0]["groups"][0]["items"]
    check(items[-2] == "user_Std_ViewFitAll", "„W górę” zmienia kolejność: %s" % items[-3:])
    ed = editor()
    ed._select(("cmd", 0, 0, "user_Std_ViewFitAll"))
    ed.do_primary()


@step(600)
def list_only():
    check("Std_ViewFitAll" not in first_group_commands() and "Std_ViewFitAll" in first_group_menu(),
          "„tylko w liście”: bez przycisku, ale w liście grupy")
    ed = editor()
    ed._select(("cmd", 0, 0, "user_Std_ViewFitAll"))
    ed.do_remove()


@step(600)
def removed():
    check("Std_ViewFitAll" not in first_group_menu(), "usunięta komenda znika z listy grupy")
    ed = editor()
    ed._select(("tab", 0))
    groups_before = len(ribbon().layout_data["tabs"][0]["groups"])
    ed._select(("group", 0, 0))
    ed.do_group()
    check(len(ribbon().layout_data["tabs"][0]["groups"]) == groups_before + 1, "nowa grupa na zakładce")
    item = ed.tree.currentItem()
    item.setText(0, "moja grupa")


@step(600)
def renamed():
    labels = [g["label"] for g in ribbon().layout_data["tabs"][0]["groups"]]
    check("MOJA GRUPA" in labels, "zmiana nazwy grupy (wielkie litery): %s" % labels)
    check([ribbon().tabs.tabText(i) for i in range(4)] == ["BRYŁA", "SZKIC", "POWIERZCHNIA", "NARZĘDZIA"],
          "wstążka działa po przeładowaniu")
    editor().do_reset()


@step(600)
def reset():
    check(not os.path.exists(R.user_layout_path()), "„Przywróć domyślny” usuwa plik użytkownika")
    check(ribbon().layout_data == R.default_layout(), "wstążka wróciła do układu domyślnego")
    check(first_group_commands()[0] == "PartDesign_Body", "pierwszy przycisk znów Nowa bryła (układ domyślny)")


run()
