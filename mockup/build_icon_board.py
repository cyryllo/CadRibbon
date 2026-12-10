#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
"""Plansza „Zestaw ikon – styl B” do makiety (canvas): wszystkie ikony z icons/iconkit.py w grupach,
w jasnym i ciemnym motywie, plus przykładowe paski wstążki.

    python3 mockup/build_icon_board.py <katalog_makiety>   ->  <katalog>/project/Ikony.dc.html
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "icons"))
import iconkit as K  # noqa: E402

OUT = sys.argv[1]
STYLE = "B"
ICONS = K.make_icons()
GROUPS = (
    ("create", "Bryła – tworzenie i powierzchnie"), ("modify", "Bryła – modyfikacja"), ("construct", "Konstrukcja"),
    ("sketch", "Szkic"), ("constraint", "Wiązania szkicu"), ("inspect", "Zbadaj"), ("file", "Plik, wstawianie i narzędzia"),
    ("cam", "CAM"), ("assembly", "Złożenia"),
)
RIBBONS = (
    ("BRYŁA", (("UTWÓRZ", ["component_new", "sketch", "pad", "pocket", "revolve", "hole"]),
               ("MODYFIKUJ", ["fillet", "chamfer", "shell", "draft", "boolean"]),
               ("KONSTRUKCJA", ["datum_plane", "datum_line"]), ("ZŁÓŻ", ["assembly_new", "insert", "joint_fixed"]),
               ("ZBADAJ", ["measure", "section"]), ("WSTAW", ["import", "image"]))),
    ("CAM", (("KONFIGURACJA", ["cam_job", "cam_workplane", "cam_sanity", "cam_post"]),
             ("NARZĘDZIA", ["cam_simulate", "cam_inspect", "cam_toolbit"]),
             ("OPERACJE", ["cam_profile", "cam_pocket", "cam_facing", "cam_helix", "cam_adaptive", "cam_drill"]),
             ("ŚCIEŻKA", ["cam_op_copy", "cam_array", "cam_dressup"]))),
    ("ZŁOŻENIE", (("ZŁOŻENIE", ["assembly_new", "insert", "solve", "asm_explode", "asm_bom"]),
                  ("ZŁĄCZA", ["asm_ground", "joint_fixed", "joint_revolute", "joint_cylindrical", "joint_slider",
                              "joint_ball", "joint_gears"]))),
)
DARK_BG, LIGHT_BG = "#2b3038", "#ffffff"


def icon(name, theme, size):
    return K.svg(name, STYLE, theme, ICONS, size).replace('<svg xmlns="http://www.w3.org/2000/svg" ',
                                                          '<svg aria-hidden="true" ')


def panel(names, theme):
    bg = DARK_BG if theme == "dark" else LIGHT_BG
    fg = "#c9d1db" if theme == "dark" else "#4a5563"
    cells = "".join(
        '<div style="display: flex; flex-direction: column; align-items: center; gap: 5px; width: 78px">%s'
        '<span style="font-size: 10px; line-height: 1.2; text-align: center; color: %s">%s</span></div>'
        % (icon(n, theme, 34), fg, ICONS[n][0]) for n in names)
    return ('<div style="flex: 1; min-width: 0; background: %s; border: 1px solid #d5dce4; border-radius: 12px; '
            'padding: 14px 12px; display: flex; flex-wrap: wrap; gap: 14px 4px; align-content: flex-start">%s</div>'
            % (bg, cells))


def ribbon(title, groups):
    parts = []
    for label, names in groups:
        icons = "".join('<div style="padding: 4px">%s</div>' % icon(n, "dark", 34) for n in names)
        parts.append('<div style="display: flex; flex-direction: column; align-items: center; gap: 2px; padding: 0 12px; '
                     'border-right: 1px solid rgba(255,255,255,0.12)"><div style="display: flex">%s</div>'
                     '<div style="font-size: 10.5px; font-weight: 600; letter-spacing: 0.08em; color: #c9d1db">%s ▾</div>'
                     '</div>' % (icons, label))
    return ('<div style="display: flex; flex-direction: column; gap: 6px"><div style="font-size: 12px; font-weight: 600; '
            'color: #5b6774">Zakładka %s – ciemny motyw, 34 px</div><div style="background: #2f343b; border-radius: 10px; '
            'padding: 10px 6px; display: flex; flex-wrap: wrap; gap: 8px 0">%s</div></div>' % (title, "".join(parts)))


sections = []
for cat, title in GROUPS:
    names = [n for n in sorted(ICONS, key=lambda n: ICONS[n][0].lower()) if ICONS[n][1] == cat]
    sections.append('<section style="display: flex; flex-direction: column; gap: 10px">'
                    '<h2 style="margin: 0; font-size: 20px; font-weight: 700">%s <span style="font-weight: 400; '
                    'color: #5b6774; font-size: 14px">· %d</span></h2>'
                    '<div style="display: flex; gap: 16px">%s%s</div></section>'
                    % (title, len(names), panel(names, "light"), panel(names, "dark")))

html = """<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<title>Zestaw ikon – styl Bryła 3D</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&amp;display=swap" rel="stylesheet">
<style>
body{margin:0}
</style>
</helmet>
<div style="width: 1600px; box-sizing: border-box; padding: 48px 40px 56px; background: #f4f6f9; color: #1d2733; font-family: Inter, system-ui, sans-serif; display: flex; flex-direction: column; gap: 36px">
<div style="display: flex; flex-direction: column; gap: 10px; max-width: 1040px">
<div style="font-size: 12px; font-weight: 600; letter-spacing: 0.08em; color: #1f6fd1">IKONY · STYL B „BRYŁA 3D”</div>
<h1 style="margin: 0; font-size: 34px; line-height: 1.15; font-weight: 700">Zestaw ikon wstążki – %(count)d ikon</h1>
<p style="margin: 0; font-size: 15px; line-height: 1.55; color: #3b4754">Kolor mówi o funkcji: niebieski – dodaje materiał, czerwony – usuwa, bursztynowy – elementy pomocnicze i wiązania, zielony – złącza i potwierdzenie, fiolet – ścieżki CAM. Na bryłach strzałki są w ciemnym motywie jasne, żeby nie zlewały się z bryłą. Skomentuj ikonę na planszy albo napisz, które poprawić.</p>
</div>
%(ribbons)s
%(sections)s
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":1600,"height":%(height)d}}'>
class Component extends DCLogic {
renderVals() { return {}; }
}
</script>
</body>
</html>
"""


def height():
    rows = 0
    for cat, _ in GROUPS:
        n = sum(1 for v in ICONS.values() if v[1] == cat)
        rows += -(-n // 9)
    return 48 + 160 + 3 * 120 + len(GROUPS) * (36 + 30 + 28) + rows * 78 + 56


H = height()
doc = html % {"count": len(ICONS), "ribbons": "\n".join(ribbon(t, g) for t, g in RIBBONS),
              "sections": "\n".join(sections), "height": H}
os.makedirs(os.path.join(OUT, "project"), exist_ok=True)
with open(os.path.join(OUT, "project", "Ikony.dc.html"), "w", encoding="utf-8") as f:
    f.write(doc)
print("Ikony.dc.html: %d znaków, wysokość %d px" % (len(doc), H))
