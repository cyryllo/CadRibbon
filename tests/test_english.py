# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
# Interfejs po angielsku: FreeCAD ustawiony na angielski (run_tests.sh -> ENGLISH_TESTS), więc dodatek wybiera
# angielski. Sprawdza wstążkę, okrągłe menu, okno ustawień, oś czasu, okno zadań i brak polskich znaków
# w tekstach dodatku; każdy tekst z tr() i etykieta układu ma tłumaczenie.
import ast, glob, json, os, re, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import App, Gui, QtCore, QtWidgets, check, ribbon, run, shot, step  # noqa: E402
from PySide6 import QtTest  # noqa: E402
import Part  # noqa: E402
from freecad.CadRibbon import cadribbon_i18n as I  # noqa: E402
from freecad.CadRibbon import cadribbon_radial as RM  # noqa: E402
from freecad.CadRibbon import cadribbon_task as T  # noqa: E402
from freecad.CadRibbon import cadribbon_timeline as TL  # noqa: E402
from freecad.CadRibbon import cadribbon_ui as R  # noqa: E402

POLISH = re.compile(r"[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]")
PKG = os.path.dirname(I.__file__)


def polish_texts(widget):
    out = []
    for w in [widget] + widget.findChildren(QtWidgets.QWidget):
        for attr in ("text", "toolTip"):
            try:
                v = getattr(w, attr)()
            except Exception:
                continue
            if isinstance(v, str) and POLISH.search(v):
                out.append(v[:40])
    return out


@step(500)
def catalog():
    check(I.language() == "en", "FreeCAD po angielsku -> dodatek po angielsku (%s)" % I.language())
    texts = []
    for f in glob.glob(os.path.join(PKG, "*.py")):
        for node in ast.walk(ast.parse(open(f, encoding="utf-8").read())):
            if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "tr" and node.args \
                    and isinstance(node.args[0], ast.Constant):
                texts.append(node.args[0].value)
    layout = json.load(open(os.path.join(PKG, "ribbon_layout.json"), encoding="utf-8"))
    texts += [c["label"] for c in layout["commands"].values()]
    texts += [t["label"] for t in layout["tabs"]] + [g["label"] for t in layout["tabs"] for g in t["groups"]]
    check(not I.missing(texts), "każdy tekst ma tłumaczenie (brak: %s)" % I.missing(texts)[:6])


@step(300)
def ribbon_texts():
    r = ribbon()
    tabs = [r.tabs.tabText(i) for i in range(4)]
    check(tabs == ["SOLID", "SKETCH", "SURFACE", "TOOLS"], "zakładki po angielsku: %s" % tabs)
    left = polish_texts(r)
    check(not left, "wstążka bez polskich tekstów: %s" % left[:6])
    labels = [o[1] for o in R.OPTIONS]
    check(any("Timeline" in t for t in labels) and not any(POLISH.search(t) for t in labels),
          "opcje po angielsku: %s" % labels[:3])
    shot("ribbon")
    doc = App.newDocument("EN")
    body = doc.addObject("PartDesign::Body", "Body")
    Gui.ActiveDocument.ActiveView.setActiveObject("pdbody", body)
    sk = body.newObject("Sketcher::SketchObject", "Sketch")
    sk.AttachmentSupport = [(body.Origin.OriginFeatures[3], "")]
    sk.MapMode = "FlatFace"
    sk.addGeometry(Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 10))
    doc.recompute()
    Gui.Selection.clearSelection()
    Gui.Selection.addSelection(sk)
    Gui.runCommand("PartDesign_Pad", 0)


@step(1500)
def task_panel():
    tv = ribbon().task_views()[0]
    titles = [label.text() for _b, label in T.sections(tv)]
    check(titles[:1] == ["EXTRUDE"], "okno zadań: tytuł po angielsku %s" % titles)
    for box in tv.findChildren(QtWidgets.QDialogButtonBox):
        b = box.button(QtWidgets.QDialogButtonBox.Ok)
        if b is not None and b.isVisible():
            b.click()


@step(1200)
def timeline():
    tl = TL._timeline
    check(not polish_texts(tl), "oś czasu bez polskich tekstów: %s" % polish_texts(tl)[:4])
    m = tl.context_menu(App.ActiveDocument.Pad, QtCore.QPoint(0, 0), run=False)
    texts = [a.text() for a in m.actions() if a.text()]
    check(texts[:2] == ["Edit", "Move marker after this feature"], "menu osi czasu: %s" % texts)
    v = Gui.ActiveDocument.ActiveView.graphicsView().viewport()
    pos = QtCore.QPoint(v.width() - 60, v.height() - 60)
    QtTest.QTest.mousePress(v, QtCore.Qt.RightButton, QtCore.Qt.NoModifier, pos)
    QtTest.QTest.mouseRelease(v, QtCore.Qt.RightButton, QtCore.Qt.NoModifier, pos)


@step(600)
def radial():
    m = RM._menu
    check(m is not None and m.isVisible(), "okrągłe menu otwarte")
    if m is not None:
        labels = [b.text() for b, *_ in m.buttons] + [b.text() for b, *_ in m.list_buttons]
        check(any("Search commands" in t for t in labels), "okrągłe menu po angielsku: %s" % labels[:4])
        check(not [t for t in labels if POLISH.search(t)], "okrągłe menu bez polskich tekstów")
        shot("radial")
        m.close()
    ribbon().open_about()


@step(1200)
def about():
    from freecad.CadRibbon import cadribbon_about as A
    dlg = A._dialog
    tabs = [dlg.tabs.tabText(i) for i in range(dlg.tabs.count())]
    check(tabs == ["About", "Shortcuts", "Settings", "Ribbon layout"], "okno ustawień po angielsku: %s" % tabs)
    html = dlg.findChild(QtWidgets.QTextBrowser).toPlainText()
    check("What it offers" in html and not POLISH.search(html), "opis „O dodatku” po angielsku")
    left = polish_texts(dlg)
    check(not left, "okno ustawień bez polskich tekstów: %s" % left[:6])
    shot("about")
    dlg.close()


run()
