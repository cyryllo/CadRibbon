# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
# „Obraz referencyjny” (CadRibbon_ImagePlane): wstawia obraz jako płaszczyznę w skali 96 DPI.
import os, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import OUT, App, QtGui, QtWidgets, check, objects, run, step  # noqa: E402
from freecad.CadRibbon import cadribbon_ui as R  # noqa: E402

IMAGE = os.path.join(OUT, "image_plane_test.png")


@step(500)
def insert_image():
    img = QtGui.QImage(192, 96, QtGui.QImage.Format_RGB32)
    img.fill(QtGui.QColor("#3c8fe8"))
    img.save(IMAGE)
    # zamiast okna wyboru pliku – od razu nasz plik
    QtWidgets.QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (IMAGE, ""))
    R.run_command("CadRibbon_ImagePlane")


@step(1000)
def image_created():
    planes = objects("Image::ImagePlane")
    check(len(planes) == 1, "utworzono płaszczyznę obrazu")
    if planes:
        p = planes[0]
        check(os.path.basename(p.ImageFile) == os.path.basename(IMAGE) and os.path.exists(p.ImageFile),
              "plik obrazu ustawiony (FreeCAD trzyma kopię w dokumencie): %s" % p.ImageFile)
        check(p.Label == "image_plane_test", "nazwa z pliku")
        check(abs(float(p.XSize) - 50.8) < 0.01 and abs(float(p.YSize) - 25.4) < 0.01,
              "rozmiar 192x96 px = 50,8 x 25,4 mm (%s x %s)" % (p.XSize, p.YSize))
    check(App.ActiveDocument is not None, "dokument utworzony automatycznie")


run()
