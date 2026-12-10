#!/usr/bin/env python3
"""Plansza „Propozycje stylu ikon” do makiety (canvas): style A/B/C z icons/iconkit.py."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "icons"))
import iconkit as K  # noqa: E402

OUT = sys.argv[1]
ICONS = K.make_icons()
STYLES = (
    ("A", "Kontur", "Spójna linia z jednym kolorem na funkcję (niebieski – dodaje materiał, czerwony – usuwa, "
                    "bursztynowy – pomocnicze, zielony – złącza, fiolet – ścieżki CAM). Lekki i nowoczesny."),
    ("B", "Bryła 3D", "Cieniowane ściany w rzucie izometrycznym, kolor mówi o funkcji. Najbardziej „CAD-owy”, "
                      "najlepiej widać kształt bryły."),
    ("C", "Kafelek", "Biały znak na kolorowym kafelku; kolor kafelka = grupa (Utwórz, Modyfikuj, Szkic, Wiązania, "
                     "CAM, Złóż…). Najłatwiej odróżnić grupy na pierwszy rzut oka."),
)
RIBBON = (("UTWÓRZ", ["component_new", "sketch", "pad", "revolve", "loft", "hole"]),
          ("MODYFIKUJ", ["pocket", "fillet", "chamfer", "shell"]),
          ("SZKIC", ["sk_line", "sk_circle", "sk_rect", "c_dimension"]),
          ("CAM", ["cam_job", "cam_profile", "cam_pocket", "cam_drill", "cam_simulate"]),
          ("ZŁÓŻ", ["asm_insert", "joint_revolute", "joint_fixed"]))
ZOOM = ["pad", "pocket", "revolve", "sketch", "cam_profile", "cam_drill", "joint_revolute", "component_new"]
DARK_BG, LIGHT_BG = "#2b3038", "#ffffff"


def icon(name, style, theme, size):
    return K.svg(name, style, theme, ICONS, size).replace('<svg xmlns="http://www.w3.org/2000/svg" ', '<svg aria-hidden="true" ')


def grid(style, theme):
    bg = DARK_BG if theme == "dark" else LIGHT_BG
    fg = "#c9d1db" if theme == "dark" else "#4a5563"
    cells = "".join(
        '<div style="display: flex; flex-direction: column; align-items: center; gap: 5px; width: 76px">%s'
        '<span style="font-size: 10px; line-height: 1.2; text-align: center; color: %s">%s</span></div>'
        % (icon(n, style, theme, 34), fg, ICONS[n][0]) for n in K.SAMPLE)
    title = "Ciemny motyw (jak u Ciebie)" if theme == "dark" else "Jasny motyw"
    return ('<div style="flex: 1; min-width: 0; background: %s; border: 1px solid #d5dce4; border-radius: 12px; '
            'padding: 16px 14px; display: flex; flex-direction: column; gap: 12px">'
            '<div style="font-size: 12px; font-weight: 600; color: %s">%s</div>'
            '<div style="display: flex; flex-wrap: wrap; gap: 14px 4px">%s</div></div>' % (bg, fg, title, cells))


def ribbon(style):
    groups = []
    for label, names in RIBBON:
        icons = "".join('<div style="padding: 4px">%s</div>' % icon(n, style, "dark", 34) for n in names)
        groups.append('<div style="display: flex; flex-direction: column; align-items: center; gap: 2px; padding: 0 12px; '
                      'border-right: 1px solid rgba(255,255,255,0.12)"><div style="display: flex">%s</div>'
                      '<div style="font-size: 10.5px; font-weight: 600; letter-spacing: 0.08em; color: #c9d1db">%s ▾</div>'
                      '</div>' % (icons, label))
    return ('<div style="background: #2f343b; border-radius: 10px; padding: 10px 6px; display: flex; flex-wrap: wrap; '
            'gap: 8px 0">%s</div>' % "".join(groups))


def zoom(style):
    row = lambda theme, bg: ('<div style="background: %s; border: 1px solid #d5dce4; border-radius: 10px; padding: 12px; '  # noqa: E731
                             'display: flex; gap: 16px; flex-wrap: wrap">%s</div>'
                             % (bg, "".join(icon(n, style, theme, 64) for n in ZOOM)))
    return '<div style="display: flex; gap: 16px; flex-wrap: wrap">%s%s</div>' % (row("light", LIGHT_BG), row("dark", DARK_BG))


sections = []
for letter, name, desc in STYLES:
    sections.append(
        '<section style="display: flex; flex-direction: column; gap: 14px">'
        '<div style="display: flex; align-items: baseline; gap: 14px">'
        '<div style="font-size: 40px; font-weight: 800; color: #1f6fd1; line-height: 1">%s</div>'
        '<h2 style="margin: 0; font-size: 26px; font-weight: 700">%s</h2></div>'
        '<p style="margin: 0; font-size: 14px; line-height: 1.5; color: #3b4754; max-width: 980px">%s</p>'
        '<div style="display: flex; gap: 16px; flex-wrap: wrap">%s%s</div>'
        '<div style="font-size: 12px; font-weight: 600; color: #5b6774">Na wstążce, ciemny motyw, rozmiar 34 px</div>%s'
        '<div style="font-size: 12px; font-weight: 600; color: #5b6774">Powiększenie 64 px</div>%s'
        '</section>' % (letter, name, desc, grid(letter, "light"), grid(letter, "dark"), ribbon(letter), zoom(letter)))

html = """<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<title>Propozycje stylu ikon</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&amp;display=swap" rel="stylesheet">
<style>
body{margin:0}
</style>
</helmet>
<div style="width: 1600px; box-sizing: border-box; padding: 48px 40px 56px; background: #f4f6f9; color: #1d2733; font-family: Inter, system-ui, sans-serif; display: flex; flex-direction: column; gap: 44px">
<div style="display: flex; flex-direction: column; gap: 10px; max-width: 1000px">
<div style="font-size: 12px; font-weight: 600; letter-spacing: 0.08em; color: #1f6fd1">IKONY · PROPOZYCJE STYLU</div>
<h1 style="margin: 0; font-size: 34px; line-height: 1.15; font-weight: 700">Wybierz styl ikon</h1>
<p style="margin: 0; font-size: 15px; line-height: 1.55; color: #3b4754">Te same 27 ikon narysowane na trzy sposoby: bryła, szkic, wiązania, pomiar, CAM i złożenia. Napisz, który styl wybierasz (A, B lub C) i które ikony poprawić. Możesz też skomentować konkretną ikonę na planszy. Po wyborze przerysuję cały zestaw (ok. 90 ikon wstążki) i dorysuję brakujące dla CAM i złożeń.</p>
</div>
%s
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":1600,"height":2450}}'>
class Component extends DCLogic {
renderVals() { return {}; }
}
</script>
</body>
</html>
""" % "\n".join(sections)

os.makedirs(os.path.join(OUT, "project"), exist_ok=True)
with open(os.path.join(OUT, "project", "Ikony.dc.html"), "w", encoding="utf-8") as f:
    f.write(html)
print(len(html))
