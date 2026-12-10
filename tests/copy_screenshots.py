#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
"""Kopiuje zrzuty z katalogu wyników testów `screenshots` / `screenshots_en` do docs/screenshots/{pl,en}
(zmniejszone do 1280 px szerokości, bez metadanych). Użycie: python3 tests/copy_screenshots.py <katalog wyników>"""
import glob
import os
import subprocess
import sys

src = sys.argv[1]
repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for prefix, lang in (("screenshots_en_", "en"), ("screenshots_", "pl")):
    out = os.path.join(repo, "docs", "screenshots", lang)
    os.makedirs(out, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(src, prefix + "*.png"))):
        name = os.path.basename(f)[len(prefix):]
        if lang == "pl" and name.startswith("en_"):
            continue
        subprocess.run(["magick", f, "-resize", "1280x", "-strip", os.path.join(out, name)], check=True)
        print(lang, name)
