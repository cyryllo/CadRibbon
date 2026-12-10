# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
# Uruchamiane BEZ dodatku na konfiguracji po test_ribbon: klasyczne paski muszą wrócić
# (dodatek nie może zostawić ich ukrytych w ustawieniach użytkownika).
import os, sys; sys.path.insert(0, os.environ["CADRIBBON_TESTS_DIR"])  # noqa: E401,E702
from harness import check, run, step, visible_native_toolbars  # noqa: E402


@step(1500)
def toolbars_visible():
    visible = visible_native_toolbars()
    check("File" in visible, "pasek Plik jest widoczny bez dodatku: %s" % visible)
    check(any(name.startswith("Part Design") for name in visible),
          "paski Part Design są widoczne bez dodatku: %s" % visible)


run()
