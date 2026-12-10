# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
# Zrzuty dokumentacji po angielsku (FreeCAD ustawiony na angielski przez run_tests.sh -> ENGLISH_TESTS).
import os
import runpy

runpy.run_path(os.path.join(os.environ["CADRIBBON_TESTS_DIR"], "test_screenshots.py"), run_name="__main__")
