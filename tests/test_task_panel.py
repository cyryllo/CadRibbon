# Okno zadań: styl jak w Fusion (nasze ikony i tytuły sekcji, OK/Anuluj na dole pod treścią),
# wyróżniony OK, OK i Anuluj działają (bez wywrotki), szkic, wyłączenie opcji przywraca wygląd FreeCAD,
# wyłączona ściąga komend.
import os, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import App, Gui, QtWidgets, check, objects, ribbon, run, shot, step  # noqa: E402
import Part  # noqa: E402
import cadribbon_task as T  # noqa: E402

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


run()
