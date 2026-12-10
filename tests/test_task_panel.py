# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
# Okno zadań: styl jak w Fusion (nasze ikony i tytuły sekcji, OK/Anuluj na dole pod treścią),
# wyróżniony OK, OK i Anuluj działają (bez wywrotki), szkic, wyłączenie opcji przywraca wygląd FreeCAD,
# wyłączona ściąga komend.
import os, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import App, Gui, QtWidgets, check, objects, ribbon, run, shot, step  # noqa: E402
import Part  # noqa: E402
from freecad.CadRibbon import cadribbon_task as T  # noqa: E402

st = {}


def view():
    views = ribbon().task_views()
    return views[0] if views else None


def parts():
    return T._parts(view())


def button(which):
    for box in view().findChildren(QtWidgets.QDialogButtonBox):
        b = box.button(which)
        if b is not None and b.isVisible():
            return b
    return None


def titles():
    return [label.text() for _box, label in T.sections(view())]


def warning_visible():
    labels = [w for w in view().findChildren(QtWidgets.QLabel) if w.objectName() == "CadRibbonTaskWarning"]
    return any(w.isVisible() for w in labels)


def warning():
    labels = [w for w in view().findChildren(QtWidgets.QLabel) if w.objectName() == "CadRibbonTaskWarning"]
    return next((w for w in labels if w.isVisible()), labels[0])


def check_layout(what):
    panel, scroll, control = parts()
    tv = view()
    top_scroll = scroll.mapTo(tv, scroll.rect().topLeft()).y()
    top_control = control.mapTo(tv, control.rect().topLeft()).y()
    check(top_control > top_scroll, "%s: OK/Anuluj pod treścią (przyciski y=%d, treść y=%d)" % (what, top_control, top_scroll))
    bottom = control.mapTo(tv, control.rect().bottomLeft()).y()
    check(bottom <= tv.height() + 1 and control.isVisible(), "%s: przyciski widoczne w panelu (dół %d, panel %d)"
          % (what, bottom, tv.height()))
    ok = button(QtWidgets.QDialogButtonBox.Ok)
    check(ok is not None and ok.icon().isNull(), "%s: OK bez ikony FreeCAD" % what)
    cancel = button(QtWidgets.QDialogButtonBox.Cancel)
    right = max(b.mapTo(tv, b.rect().topRight()).x() for b in (ok, cancel) if b is not None)
    check(right > tv.width() - 60, "%s: OK i Anuluj po prawej (%d z %d)" % (what, right, tv.width()))


@step(500)
def open_pad():
    doc = App.newDocument("T")
    body = doc.addObject("PartDesign::Body", "Body")
    Gui.ActiveDocument.ActiveView.setActiveObject("pdbody", body)
    sk = body.newObject("Sketcher::SketchObject", "Sketch")
    sk.AttachmentSupport = [(body.Origin.OriginFeatures[3], "")]
    sk.MapMode = "FlatFace"
    sk.addGeometry(Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 10))
    doc.recompute()
    Gui.Selection.addSelection(sk)
    Gui.runCommand("PartDesign_Pad", 0)


@step(1500)
def styled():
    tv = view()
    check(tv is not None, "jest panel zadań")
    check("QSint--TaskHeader" in tv.styleSheet(), "panel zadań ma styl wstążki")
    ok = button(QtWidgets.QDialogButtonBox.Ok)
    check(ok is not None and ok.property("cadribbon") == "ok", "przycisk OK jest wyróżniony")
    check(titles()[:1] == ["WYCIĄGNIĘCIE"], "tytuł pierwszej sekcji jak w Fusion: %s" % titles())
    check(all(t == t.upper() for t in titles()), "tytuły sekcji wielkimi literami: %s" % titles())
    label = T.sections(tv)[0][1]
    check(label.iconSize().width() == T.HEADER_ICON and not label.icon().isNull(), "nagłówek ma naszą ikonę")
    check_layout("wyciągnięcie")
    check(not warning_visible(), "poprawne wyciągnięcie: bez ostrzeżenia")
    shot("pad_dialog")
    st["active"] = []


@step(300)
def stable1():
    st["active"].append(bool(Gui.Control.activeDialog()))


@step(300)
def stable2():
    st["active"].append(bool(Gui.Control.activeDialog()))
    check(st["active"] == [True, True], "aktywne okno zadań stabilne: %s" % st["active"])
    button(QtWidgets.QDialogButtonBox.Ok).click()


@step(1000)
def pad_done():
    check(not Gui.Control.activeDialog(), "OK zamknął okno zadań")
    pad = objects("PartDesign::Pad")
    check(len(pad) == 1 and pad[0].Shape.Volume > 1, "OK utworzył wyciągnięcie")
    # krawędź do zaokrąglenia, potem Anuluj
    Gui.Selection.clearSelection()
    Gui.Selection.addSelection(pad[0], "Edge1")
    Gui.runCommand("PartDesign_Fillet", 0)


@step(1500)
def fillet_dialog():
    check(titles()[:1] == ["ZAOKRĄGLENIE"], "zaokrąglenie: tytuł %s" % titles())
    check_layout("zaokrąglenie")
    shot("fillet_dialog")
    button(QtWidgets.QDialogButtonBox.Cancel).click()


@step(1000)
def fillet_cancelled():
    check(not Gui.Control.activeDialog(), "Anuluj zamknął okno zadań")
    check(not objects("PartDesign::Fillet"), "Anuluj nie zostawił zaokrąglenia")
    Gui.ActiveDocument.setEdit("Sketch")


@step(1500)
def sketch_dialog():
    t = titles()
    check(t[:1] == ["SZKIC"] and "WIĄZANIA" in t, "szkic: sekcje %s" % t)
    panel, scroll, control = parts()
    check(control.mapTo(view(), control.rect().topLeft()).y() > scroll.mapTo(view(), scroll.rect().topLeft()).y(),
          "szkic: przyciski pod treścią")
    shot("sketch_dialog")
    ribbon().set_option("task_style", False)  # wyłączenie w trakcie: wygląd FreeCAD wraca


@step(800)
def restored():
    panel, scroll, control = parts()
    check(control.mapTo(view(), control.rect().topLeft()).y() < scroll.mapTo(view(), scroll.rect().topLeft()).y(),
          "po wyłączeniu opcji przyciski wracają na górę")
    check(scroll.maximumHeight() == 16777215, "po wyłączeniu opcji obszar przewijany bez ograniczenia")
    t = titles()
    check(t and t[0] != "SZKIC" and t[0] != t[0].upper(), "po wyłączeniu opcji tytuły FreeCAD: %s" % t)
    ribbon().set_option("task_style", True)


@step(800)
def styled_again():
    check(titles()[:1] == ["SZKIC"], "po ponownym włączeniu znów nasz wygląd: %s" % titles())
    Gui.ActiveDocument.resetEdit()


@step(1000)
def no_watchers():
    # bez otwartego okna zadań panel nie może pokazywać listy komend („Narzędzia do modelowania”)
    tv = view()
    labels = [w.text() for w in tv.findChildren(QtWidgets.QLabel) if w.isVisible()] if tv else []
    check(not Gui.Control.activeDialog(), "okno zadań zamknięte")
    check(not any("modelowania" in t for t in labels), "brak ściągi komend w panelu: %s" % labels[:5])
    panel, scroll, control = parts()
    check(scroll.maximumHeight() == 16777215, "bez okna zadań obszar przewijany bez ograniczenia")



@step(500)
def broken_shell():
    # przypadek użytkownika: walec z zaokrągloną górną krawędzią, skorupa do środka na górnej ścianie
    doc = App.newDocument("Skorupa")
    body = doc.addObject("PartDesign::Body", "Body")
    Gui.ActiveDocument.ActiveView.setActiveObject("pdbody", body)
    sk = body.newObject("Sketcher::SketchObject", "Sketch")
    sk.AttachmentSupport = [(body.Origin.OriginFeatures[3], "")]
    sk.MapMode = "FlatFace"
    sk.addGeometry(Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 15))
    pad = body.newObject("PartDesign::Pad", "Pad")
    pad.Profile = sk
    pad.Length = 10
    doc.recompute()
    edge = [i for i, e in enumerate(pad.Shape.Edges) if abs(e.CenterOfMass.z - 10) < 1e-6 and e.Length > 1][0]
    fillet = body.newObject("PartDesign::Fillet", "Fillet")
    fillet.Base = (pad, ["Edge%d" % (edge + 1)])
    fillet.Radius = 3
    doc.recompute()
    top = [i for i, f in enumerate(fillet.Shape.Faces)
           if abs(f.CenterOfMass.z - 10) < 1e-6 and f.Surface.TypeId == "Part::GeomPlane"][0]
    Gui.Selection.clearSelection()
    Gui.Selection.addSelection(fillet, "Face%d" % (top + 1))
    Gui.runCommand("PartDesign_Thickness", 0)


@step(2500)
def shell_warning():
    t = objects("PartDesign::Thickness")[-1]
    st["shell"] = t
    check(not t.Shape.isValid(), "FreeCAD dał uszkodzoną skorupę (przypadek użytkownika)")
    check(warning_visible() and "Skorupa" in warning().text(), "ostrzeżenie w oknie zadań: %s"
          % (warning().text()[:60] if warning_visible() else "-"))
    panel, scroll, control = parts()
    y = lambda w: w.mapTo(view(), w.rect().topLeft()).y()  # noqa: E731
    check(y(scroll) < y(warning()) < y(control), "ostrzeżenie między treścią a przyciskami")
    img = warning().grab().toImage()
    c = img.pixelColor(img.width() // 2, 3)
    check(c.red() > 150 and c.green() < 80, "ostrzeżenie ma czerwone tło (%s)" % (c.name(),))
    check(control is not None and control.isVisible(), "drugi dokument: panel z przyciskami znaleziony")
    check_layout("skorupa (drugi dokument)")
    shot("shell_warning")
    t.Reversed = not t.Reversed  # na zewnątrz – FreeCAD liczy poprawnie
    App.ActiveDocument.recompute()


@step(1000)
def shell_fixed():
    check(st["shell"].Shape.isValid() and not warning_visible(), "poprawna skorupa: ostrzeżenie znika")
    st["shell"].Reversed = not st["shell"].Reversed
    App.ActiveDocument.recompute()


@step(1000)
def shell_accept_broken():
    check(warning_visible(), "znów uszkodzona: ostrzeżenie wraca")
    button(QtWidgets.QDialogButtonBox.Ok).click()


@step(1200)
def shell_banner():
    banners = [w for w in Gui.getMainWindow().findChildren(QtWidgets.QLabel) if w.objectName() == "CadRibbonShapeBanner"]
    check(banners and banners[0].isVisible() and "Thickness" in banners[0].text(),
          "po zatwierdzeniu uszkodzonej skorupy komunikat nad widokiem 3D")
    shot("shell_banner")
    pad = objects("PartDesign::Pad")[-1]
    pad.Length = 0  # FreeCAD nie przeliczy (stan Invalid, brak kształtu)
    App.ActiveDocument.recompute()
    Gui.ActiveDocument.setEdit(pad.Name)


@step(1500)
def failed_recompute_warning():
    check("Invalid" in objects("PartDesign::Pad")[-1].State, "wyciągnięcie o długości 0 nie przeliczone")
    check(warning_visible() and "nie da się policzyć" in warning().text(),
          "operacja nieprzeliczona: ostrzeżenie w oknie zadań (%s)" % (warning().text()[:50] if warning_visible() else "-"))
    button(QtWidgets.QDialogButtonBox.Cancel).click()


run()
