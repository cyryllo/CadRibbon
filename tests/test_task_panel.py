# Okno zadań: odświeżony styl, wyróżniony przycisk OK, wyłączona ściąga komend.
import os, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import App, Gui, QtWidgets, check, ribbon, run, shot, step  # noqa: E402
import Part  # noqa: E402


@step(500)
def open_pad():
    doc = App.newDocument("T")
    body = doc.addObject("PartDesign::Body", "Body")
    sk = body.newObject("Sketcher::SketchObject", "Sketch")
    sk.AttachmentSupport = [(body.Origin.OriginFeatures[3], "")]
    sk.MapMode = "FlatFace"
    sk.addGeometry(Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 10))
    doc.recompute()
    Gui.Selection.addSelection(sk)
    Gui.runCommand("PartDesign_Pad", 0)


@step(1500)
def styled():
    views = ribbon().task_views()
    check(len(views) == 1, "jest panel zadań")
    check("QSint--TaskHeader" in views[0].styleSheet(), "panel zadań ma styl wstążki")
    oks = [b for box in views[0].findChildren(QtWidgets.QDialogButtonBox)
           for b in [box.button(QtWidgets.QDialogButtonBox.Ok)] if b is not None]
    check(oks and oks[0].property("cadribbon") == "ok", "przycisk OK jest wyróżniony")
    shot("pad_dialog")
    Gui.Control.closeDialog()
    App.ActiveDocument.recompute()


@step(800)
def no_watchers():
    # bez otwartego okna zadań panel nie może pokazywać listy komend („Narzędzia do modelowania”)
    views = ribbon().task_views()
    labels = [w.text() for w in views[0].findChildren(QtWidgets.QLabel) if w.isVisible()] if views else []
    check(not Gui.Control.activeDialog(), "okno zadań zamknięte")
    check(not any("modelowania" in t for t in labels), "brak ściągi komend w panelu: %s" % labels[:5])


run()
