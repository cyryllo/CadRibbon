#!/usr/bin/env python3
"""Generuje zestaw ikon SVG 24x24 dla wstążki FreeCAD (własny styl, płaski, 2 kolory).

Uruchom:  python3 gen_icons.py   -> ../CadRibbon/icons/light i ../CadRibbon/icons/dark
"""
import math
import os

PALETTES = {
    "light": dict(D="#2b3644", F="#e4e9ef", F2="#c3ced9", A="#1f6fd1", AF="#a8cbf3", O="#e07b1f", OF="#fde2c6",
                  R="#d14343", RF="#f7caca", G="#2e9e5b", GF="#d6f0e0", GR="#8d99a6", P="#ffffff"),
    "dark": dict(D="#c9d3de", F="#4b5766", F2="#38424f", A="#5ea6f5", AF="#2c5d93", O="#f39a4a", OF="#6b4423",
                 R="#f07070", RF="#6e2f2f", G="#4cc283", GF="#1f4d35", GR="#8d99a6", P="#2b323b"),
}
globals().update(PALETTES["light"])

def svg(body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
            'stroke-linecap="round" stroke-linejoin="round" stroke-width="1.4">' + body + '</svg>\n')

def poly(pts, fill="none", stroke=None, extra=""):
    stroke = globals()['D'] if stroke is None else stroke
    return f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" {extra}/>'

def pl(pts, stroke=None, w=1.4, extra=""):
    stroke = globals()['D'] if stroke is None else stroke
    return f'<polyline points="{pts}" stroke="{stroke}" stroke-width="{w}" {extra}/>'

def ln(x1, y1, x2, y2, stroke=None, w=1.4, extra=""):
    stroke = globals()['D'] if stroke is None else stroke
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{w}" {extra}/>'

def path(d, stroke=None, fill="none", w=1.4, extra=""):
    stroke = globals()['D'] if stroke is None else stroke
    return f'<path d="{d}" stroke="{stroke}" fill="{fill}" stroke-width="{w}" {extra}/>'

def circ(cx, cy, r, fill="none", stroke=None, w=1.4, extra=""):
    stroke = globals()['D'] if stroke is None else stroke
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" {extra}/>'

def ell(cx, cy, rx, ry, fill="none", stroke=None, w=1.4, extra=""):
    stroke = globals()['D'] if stroke is None else stroke
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" {extra}/>'

def rect(x, y, w, h, fill="none", stroke=None, sw=1.4, rx=0, extra=""):
    stroke = globals()['D'] if stroke is None else stroke
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'

def dot(x, y, r=1.5, fill=None):
    fill = globals()['D'] if fill is None else fill
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'

DASH = 'stroke-dasharray="2 2"'

def box(top=None, dy=0, dx=0, s=1.0):
    top = globals()['F'] if top is None else top
    def p(pts):
        out = []
        for x, y in pts:
            out.append(f"{round(12 + (x - 12) * s + dx, 2)},{round(12 + (y - 12) * s + dy, 2)}")
        return " ".join(out)
    return (poly(p([(4, 9), (12, 13), (12, 20), (4, 16)]), F) +
            poly(p([(12, 13), (20, 9), (20, 16), (12, 20)]), F2) +
            poly(p([(4, 9), (12, 5), (20, 9), (12, 13)]), top))

def badge_plus():
    return (circ(18, 18, 5, A, "#ffffff", 1.4) +
            ln(18, 15.4, 18, 20.6, "#ffffff", 1.8) + ln(15.4, 18, 20.6, 18, "#ffffff", 1.8))

def badge_check():
    return circ(18, 18, 5, G, "#ffffff", 1.4) + pl("15.6,18.2 17.3,19.8 20.4,16.4", "#ffffff", 1.8)

def arrow_head(x, y, dx, dy, size=2.6, stroke=None, w=1.6):
    stroke = globals()['D'] if stroke is None else stroke
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    a = (round(x - ux * size + px * size * 0.9, 2), round(y - uy * size + py * size * 0.9, 2))
    b = (round(x - ux * size - px * size * 0.9, 2), round(y - uy * size - py * size * 0.9, 2))
    return pl(f"{a[0]},{a[1]} {x},{y} {b[0]},{b[1]}", stroke, w)

def arrow(x1, y1, x2, y2, stroke=None, w=1.6):
    stroke = globals()['D'] if stroke is None else stroke
    return ln(x1, y1, x2, y2, stroke, w) + arrow_head(x2, y2, x2 - x1, y2 - y1, stroke=stroke, w=w)

def doc(fill=None):
    fill = globals()['F'] if fill is None else fill
    return path("M6 3 H14 L18 7 V21 H6 Z", D, fill) + path("M14 3 V7 H18", D)

def regular(cx, cy, r, n, rot=-90):
    pts = []
    for i in range(n):
        a = math.radians(rot + i * 360 / n)
        pts.append(f"{round(cx + r * math.cos(a), 2)},{round(cy + r * math.sin(a), 2)}")
    return " ".join(pts)

def gear():
    pts = []
    n = 8
    for i in range(n * 2):
        a0 = math.radians(i * 360 / (n * 2) - 6)
        a1 = math.radians(i * 360 / (n * 2) + 6)
        r = 9 if i % 2 == 0 else 6.8
        pts.append(f"{round(12 + r * math.cos(a0), 2)},{round(12 + r * math.sin(a0), 2)}")
        pts.append(f"{round(12 + r * math.cos(a1), 2)},{round(12 + r * math.sin(a1), 2)}")
    return poly(" ".join(pts), F, D) + circ(12, 12, 3, AF, A)

def ruler():
    out = poly("2.5,16 16,2.5 21.5,8 8,21.5", OF, O)
    for t in (0.18, 0.34, 0.5, 0.66, 0.82):
        x = 2.5 + (16 - 2.5) * t
        y = 16 + (2.5 - 16) * t
        L = 3.2 if t == 0.5 else 2.0
        out += ln(round(x, 2), round(y, 2), round(x + L * 0.707, 2), round(y + L * 0.707, 2), O, 1.3)
    return out

def polar():
    out = circ(12, 12, 7.5, "none", GR, 1.1, DASH)
    for i in range(6):
        a = math.radians(-90 + i * 60)
        x, y = round(12 + 7.5 * math.cos(a), 2), round(12 + 7.5 * math.sin(a), 2)
        out += circ(x, y, 2.2, F if i == 0 else AF, D if i == 0 else A)
    return out + dot(12, 12, 1.3, O)

def make_icons():
    CYL = (path("M5 7 V17 A7 2.5 0 0 0 19 17 V7", D, F) + ell(12, 7, 7, 2.5, AF, D))
    PATCH = "M3 15 Q 8 6 13 6 Q 19 7 21 10 Q 17 15 13 20 Q 7 19 3 15 Z"

    ICONS = {
        # --- plik / edycja ---
        "file_new": doc(P) + ln(9, 14, 15, 14, A, 1.8) + ln(12, 11, 12, 17, A, 1.8),
        "file_open": path("M3 6 H9 L11 8 H20 V18 H3 Z", D, F) + path("M3 18 L6 11 H22 L19 18 Z", A, AF),
        "save": rect(4, 4, 16, 16, F, D, 1.4, 1.5) + rect(8, 4, 8, 5, P, D) + rect(7, 13, 10, 7, P, D),
        "undo": path("M9 6 L4 11 L9 16", D, w=1.8) + path("M4 11 H14 A5 5 0 0 1 14 21 H11", D, w=1.8),
        "search": circ(10.5, 10.5, 6.5, "none", D, 1.9) + ln(15.3, 15.3, 20.5, 20.5, A, 2.4),
        "help": circ(12, 12, 9, "none", D, 1.7) + path("M9.3 9.6 A2.8 2.8 0 1 1 12.6 12.4 Q12 12.8 12 13.8 V14.3", A, w=2) + dot(12, 17.3, 1.3, A),
        "redo": path("M15 6 L20 11 L15 16", D, w=1.8) + path("M20 11 H10 A5 5 0 0 0 10 21 H13", D, w=1.8),
        "home": path("M3.5 11.5 L12 4 L20.5 11.5", D, w=1.8) + path("M6 10 V20 H18 V10", D, F) + rect(10, 14, 4, 6, AF, A, 1.4, 0.6),

        # --- bryła: utwórz ---
        "body_new": box() + badge_plus(),
        "component_new": rect(2, 2, 18.5, 18.5, "none", A, 1.4, 3.5, 'stroke-dasharray="2.4 1.8"') + box(s=0.62, dx=-1.2, dy=-1.6) + badge_plus(),
        "body": box(AF),
        "sketch": (poly("2,15 11,19.5 22,14 13,9.5", F) + poly("7,14.6 11,16.6 16,14.1 12,12.1", "none", A, 'stroke-width="1.6"') +
                   path("M14.5 10.5 L20 4 L22 6 L16.5 12.5 L14 13 Z", O, OF)),
        "pad": (poly("4,11 12,15 12,21 4,17", F) + poly("12,15 20,11 20,17 12,21", F2) +
                poly("4,11 12,7 20,11 12,15", AF, A) + arrow(12, 11, 12, 1.8, A, 1.8)),
        "pocket": box() + poly("8.5,9 12,7.25 15.5,9 12,10.75", RF, R) + arrow(12, 0.8, 12, 7.6, R, 1.8),
        "revolve": (ln(6, 2, 6, 22, O, 1.4, DASH) + poly("8,6 13,6 13,9 11,9 11,15 13,15 13,18 8,18", AF, A) +
                    path("M15 4.5 A8 7.5 0 0 1 15 19.5", D, w=1.6) + pl("17.4,17.6 15,19.5 17.6,21", D, 1.6)),
        "groove": CYL + path("M5 12.5 A7 2.5 0 0 0 19 12.5", R, w=2.6),
        "loft": (path("M5 18 L8 6.5 L16 6.5 L19 18 Z", "none", AF, 0, 'fill-opacity="0.5"').replace('fill="none"', f'fill="{AF}"', 1) +
                 ell(12, 18, 7, 2.5, "none", A, 1.6) + poly("8,6.5 12,4.5 16,6.5 12,8.5", AF, A) +
                 ln(5, 18, 8, 6.5) + ln(19, 18, 16, 6.5)),
        "sweep": (path("M4 19 C 4 11, 12 15, 13 9 S 18 4, 21 4", D, w=6.2) +
                  path("M4 19 C 4 11, 12 15, 13 9 S 18 4, 21 4", AF, w=4) + ell(4, 19, 3, 1.4, F, A)),
        "helix": ln(12, 2, 12, 22, O, 1.2, DASH) + pl("6,20 18,17 6,14 18,11 6,8 18,5", A, 1.7) + dot(6, 20, 1.4, A) + dot(18, 5, 1.4, A),
        "box": box(AF),
        "cylinder": CYL,
        "hole": (poly("3,15 12,19.5 12,15.5 3,11", F) + poly("12,19.5 21,15 21,11 12,15.5", F2) +
                 poly("3,11 12,6.5 21,11 12,15.5", F) + ell(12, 11, 3.6, 1.8, D, A, 1.4) +
                 ln(12, 1.5, 12, 8.6, A, 1.4, DASH)),
        "mirror": (ln(12, 2, 12, 22, O, 1.4, DASH) + poly("3,18 3,9 9,6.5 9,18", F) + poly("21,18 21,9 15,6.5 15,18", AF, A)),
        "pattern_linear": (rect(2.5, 6, 5, 5, F, D, 1.4, 0.8) + rect(9.5, 6, 5, 5, AF, A, 1.4, 0.8) +
                           rect(16.5, 6, 5, 5, AF, A, 1.4, 0.8) + arrow(3, 16, 21, 16, D, 1.5)),
        "pattern_polar": polar(),

        # --- bryła: modyfikuj ---
        "fillet": path("M4 20 V10 A6 6 0 0 1 10 4 H20 V20 Z", D, F) + path("M4 10 A6 6 0 0 1 10 4", A, w=2.6),
        "chamfer": path("M4 20 V10 L10 4 H20 V20 Z", D, F) + ln(4, 10, 10, 4, A, 2.6),
        "shell": box() + poly("7.5,9 12,6.8 16.5,9 12,11.2", "#b4c1ce", A) + ln(12, 11.2, 12, 13, A, 1.2),
        "draft": poly("6,20 18,20 15,5 9,5", F) + ln(18, 20, 18, 4, O, 1.3, DASH) + ln(18, 20, 15, 5, A, 2.4),
        "boolean": (circ(9, 12, 6.5, AF, D) + circ(15, 12, 6.5, AF, D) +
                    circ(9, 12, 5.8, AF, "none") + circ(15, 12, 5.8, AF, "none")),
        "transform": (arrow(12, 12, 12, 2.5) + arrow(12, 12, 12, 21.5) + arrow(12, 12, 2.5, 12) + arrow(12, 12, 21.5, 12) +
                      rect(9.3, 9.3, 5.4, 5.4, AF, A, 1.4, 0.8)),

        # --- bryła: konstrukcja ---
        "datum_plane": poly("2,15 10,19.5 22,13 14,8.5", OF, O) + arrow(12, 14, 12, 3.5, O, 1.5),
        "datum_line": poly("2,17 10,21 22,14 14,10", F, GR) + ln(5, 19, 19, 5, O, 2) + circ(5, 19, 1.6, P, O) + circ(19, 5, 1.6, P, O),
        "datum_point": (circ(12, 12, 3, OF, O, 1.6) + ln(12, 3, 12, 8, O) + ln(12, 16, 12, 21, O) +
                        ln(3, 12, 8, 12, O) + ln(16, 12, 21, 12, O)),
        "local_cs": (arrow(7, 17, 21, 17, "#d14343", 1.6) + arrow(7, 17, 15, 10.5, "#2e9e5b", 1.6) +
                     arrow(7, 17, 7, 3, A, 1.6) + dot(7, 17, 1.8, D)),
        "binder": rect(2.5, 9, 11, 6, "none", D, 1.8, 3) + rect(10.5, 9, 11, 6, "none", A, 1.8, 3),
        "clone": rect(3, 3, 12, 12, F, D, 1.4, 1.5) + rect(9, 9, 12, 12, AF, A, 1.4, 1.5),

        # --- złożenie ---
        "assembly": (poly("7,5 12,7.5 12,11.5 7,9", F) + poly("12,7.5 17,5 17,9 12,11.5", F2) + poly("7,5 12,2.5 17,5 12,7.5", AF, A) +
                     poly("4,13 12,17 12,21 4,17", F) + poly("12,17 20,13 20,17 12,21", F2) + poly("4,13 12,9 20,13 12,17", F)),
        "assembly_new": None,  # uzupełnione niżej
        "insert": (poly("4,12 12,16 12,22 4,18", F) + poly("12,16 20,12 20,18 12,22", F2) + poly("4,12 12,8 20,12 12,16", AF, A) +
                   arrow(12, 1, 12, 10.5, A, 1.8)),
        "joint_fixed": rect(2.5, 7, 9, 10, F, D, 1.4, 1) + rect(12.5, 7, 9, 10, AF, A, 1.4, 1) + circ(12, 12, 3, P, O, 1.8) + dot(12, 12, 1.1, O),
        "joint_revolute": (circ(12, 13, 6.5, F, D) + circ(12, 13, 2.2, O, O) +
                           path("M4.5 8.5 A9 9 0 0 1 19.5 8.5", A, w=1.6) + pl("16.9,7.6 19.5,8.5 19.6,5.8", A, 1.6)),
        "joint_slider": (rect(2, 15, 20, 3.5, F2, D, 1.4, 0.8) + rect(8, 9, 8, 6, AF, A, 1.4, 0.8) +
                         arrow(12, 5, 21, 5, O, 1.5) + arrow(12, 5, 3, 5, O, 1.5)),
        "solve": circ(12, 12, 9, GF, G, 1.6) + pl("7.5,12.5 10.8,15.5 16.5,9", G, 2),

        # --- zbadaj / wstaw ---
        "measure": ruler(),
        "section": box() + poly("6,3 18,9 18,21 6,15", OF, O, 'fill-opacity="0.8"'),
        "check": box() + badge_check(),
        "import": path("M4 14 V20 H20 V14", D, w=1.8) + arrow(12, 3, 12, 15.5, A, 1.8),
        "image": (rect(3, 5, 18, 14, F, D, 1.4, 1.5) + path("M3 17 L9 11 L13 15 L16 12 L21 17 V19 H3 Z", A, AF) +
                  circ(16, 8.8, 1.8, O, O)),

        # --- szkic: utwórz ---
        "sk_line": ln(5, 19, 19, 5, A, 1.8) + dot(5, 19) + dot(19, 5),
        "sk_polyline": pl("4,18 9,8 15,15 20,6", A, 1.8) + dot(4, 18) + dot(9, 8) + dot(15, 15) + dot(20, 6),
        "sk_rect": rect(4, 6, 16, 12, "none", A, 1.8) + dot(4, 6) + dot(20, 6) + dot(4, 18) + dot(20, 18),
        "sk_circle": circ(12, 12, 7.5, "none", A, 1.8) + dot(12, 12, 1.4) ,
        "sk_arc": path("M5 17 A7 7 0 0 1 19 17", A, w=1.8) + dot(5, 17) + dot(19, 17) + dot(12, 17, 1.2, GR),
        "sk_slot": path("M8 8 H16 A4 4 0 0 1 16 16 H8 A4 4 0 0 1 8 8 Z", A, w=1.8) + dot(8, 12, 1.2) + dot(16, 12, 1.2),
        "sk_polygon": poly(regular(12, 12, 8.5, 6), "none", A, 'stroke-width="1.8"') + dot(12, 12, 1.2),
        "sk_spline": (pl("4,18 8,4 16,20 20,6", GR, 1.1, DASH) + path("M4 18 C8 4, 16 20, 20 6", A, w=1.8) +
                      circ(8, 4, 1.3, P, D, 1.1) + circ(16, 20, 1.3, P, D, 1.1) + dot(4, 18) + dot(20, 6)),
        "sk_point": circ(12, 12, 5, "none", GR, 1.1, DASH) + dot(12, 12, 2.6, A),
        "sk_external": (poly("5,4 15,4 19,9 9,9", F) + ln(9, 9, 9, 18, GR, 1.1, DASH) + ln(19, 9, 19, 18, GR, 1.1, DASH) +
                        ln(9, 18, 19, 18, "#b4369f", 2) + dot(9, 18, 1.4, "#b4369f") + dot(19, 18, 1.4, "#b4369f")),

        # --- szkic: modyfikuj ---
        "sk_fillet": ln(4, 20, 4, 11, D, 1.6) + ln(11, 4, 20, 4, D, 1.6) + path("M4 11 A7 7 0 0 1 11 4", A, w=2.2) + dot(4, 11, 1.4, A) + dot(11, 4, 1.4, A),
        "sk_trim": ln(4, 12, 12, 12, D, 1.8) + ln(12, 12, 20, 12, R, 1.8, DASH) + ln(12, 4, 12, 20, D, 1.8) + dot(12, 12, 1.4),
        "sk_extend": ln(3, 18, 12, 9, A, 1.8) + ln(12, 9, 18, 3, A, 1.8, DASH) + ln(18, 1, 18, 12, D, 1.8) + dot(3, 18),
        "sk_offset": path("M4 19 C 8 9, 16 9, 20 19", A, w=1.8) + path("M3 13 C 7 3, 17 3, 21 13", D, w=1.4, extra=DASH),
        "sk_mirror": ln(12, 2, 12, 22, O, 1.4, DASH) + pl("4,17 6,8 10,12", A, 1.8) + pl("20,17 18,8 14,12", A, 1.8, 'stroke-opacity="0.55"'),
        "sk_construction": ln(4, 20, 20, 4, "#3c8fe8", 1.8, 'stroke-dasharray="3 2"') + circ(4, 20, 1.6, P, "#3c8fe8") + circ(20, 4, 1.6, P, "#3c8fe8"),

        # --- szkic: wiązania ---
        "c_dimension": (ln(5, 18, 19, 18, A, 1.8) + ln(5, 6, 5, 20, GR, 1.1) + ln(19, 6, 19, 20, GR, 1.1) +
                        arrow(12, 9, 5.6, 9, O, 1.5) + arrow(12, 9, 18.4, 9, O, 1.5)),
        "c_coincident": ln(4, 18, 12, 12, A, 1.8) + ln(12, 12, 20, 16, A, 1.8) + circ(12, 12, 2.6, O, P, 1.2),
        "c_horizontal": ln(4, 15, 20, 15, A, 1.8) + dot(4, 15) + dot(20, 15) + ln(9, 9, 15, 9, O, 2.4),
        "c_vertical": ln(12, 4, 12, 20, A, 1.8) + dot(12, 4) + dot(12, 20) + ln(17, 9, 17, 15, O, 2.4),
        "c_parallel": ln(3, 15, 13, 5, A, 1.8) + ln(11, 19, 21, 9, A, 1.8) + ln(14.5, 14, 16.5, 12, O, 2) + ln(16.5, 16, 18.5, 14, O, 2),
        "c_perpendicular": pl("5,5 5,19 19,19", A, 1.8) + path("M5 14 H10 V19", O, w=1.6),
        "c_tangent": circ(10, 14, 6, "none", A, 1.8) + ln(3, 8, 21, 8, D, 1.6) + dot(10, 8, 1.8, O),
        "c_equal": ln(3, 7, 13, 7, A, 1.8) + ln(11, 17, 21, 17, A, 1.8) + ln(15, 10.5, 20, 10.5, O, 1.8) + ln(15, 13.2, 20, 13.2, O, 1.8),
        "c_symmetric": ln(4, 20, 20, 4, O, 1.4, DASH) + dot(7, 9, 2, A) + dot(15, 17, 2, A) + ln(8.4, 10.4, 13.6, 15.6, GR, 1.1),
        "c_lock": rect(6, 11, 12, 9, OF, O, 1.6, 1.5) + path("M8.5 11 V8 A3.5 3.5 0 0 1 15.5 8 V11", O, w=1.6) + dot(12, 15.5, 1.3, O),
        "sk_leave": rect(3, 3, 18, 18, GF, G, 1.6, 3) + pl("7.5,12.5 10.8,15.5 16.5,9", G, 2.2),

        # --- powierzchnia ---
        "surf_fill": path(PATCH, A, AF) + path("M8 9.5 Q 12 12 17 9.5", A, w=0.9, extra='stroke-opacity="0.6"') + path("M10 7 Q 11 13 9 18", A, w=0.9, extra='stroke-opacity="0.6"'),
        "surf_boundary": path(PATCH, "none", AF) + path(PATCH, O, w=2) + dot(3, 15, 1.6, D) + dot(13, 6, 1.6, D) + dot(21, 10, 1.6, D) + dot(13, 20, 1.6, D),
        "surf_sections": (path("M3 18 Q 8 14 13 17 T 21 16 L 21 6 Q 16 3 13 7 T 3 8 Z", "none", AF, 0, 'fill-opacity="0.6"').replace('fill="none"', f'fill="{AF}"', 1) +
                          path("M3 8 Q 8 4 13 7 T 21 6", A, w=1.6) + path("M3 13 Q 8 9 13 12 T 21 11", A, w=1.6) + path("M3 18 Q 8 14 13 17 T 21 16", A, w=1.6)),
        "surf_extend": path("M3 16 Q 6 8 12 7 L 13 17 Q 8 18 3 16 Z", A, AF) + path("M12 7 L 19 6 L 20 16 L 13 17", A, w=1.3, extra=DASH),
        "surf_blend": path("M2 19 Q 6 17 8 13", D, w=1.8) + path("M22 5 Q 18 7 16 11", D, w=1.8) + path("M8 13 C 10 8, 14 16, 16 11", A, w=2.2) + dot(8, 13, 1.4, O) + dot(16, 11, 1.4, O),
        "surf_offset": (path("M3 10 Q 8 3 13 3 Q 19 4 21 6 Q 17 10 13 14 Q 7 13 3 10 Z", D, F) +
                        path("M3 17 Q 8 10 13 10 Q 19 11 21 13 Q 17 17 13 21 Q 7 20 3 17 Z", A, AF)),

        # --- narzędzia ---
        "macro_run": doc() + poly("10,11 10,18.5 16,14.75", A, A),
        "macro_record": doc() + circ(12, 14.5, 3.6, R, R),
        "addons": rect(3, 3, 7.5, 7.5, F, D, 1.4, 1.2) + rect(13.5, 3, 7.5, 7.5, F, D, 1.4, 1.2) + rect(3, 13.5, 7.5, 7.5, F, D, 1.4, 1.2) + poly("17.25,12.2 22.3,17.25 17.25,22.3 12.2,17.25", AF, A),
        "prefs": gear(),
        "customize": (ln(4, 6, 20, 6) + ln(4, 12, 20, 12) + ln(4, 18, 20, 18) +
                      circ(9, 6, 2.2, AF, A) + circ(15, 12, 2.2, AF, A) + circ(7, 18, 2.2, AF, A)),
        "spreadsheet": (rect(3, 4, 18, 16, P, D, 1.4, 1.5) + rect(3, 4, 18, 4, AF, A, 1.4, 1.5) +
                        ln(9, 4, 9, 20, D, 1) + ln(15, 4, 15, 20, D, 1) + ln(3, 12, 21, 12, D, 1) + ln(3, 16, 21, 16, D, 1)),
    }
    ICONS["assembly_new"] = ICONS["assembly"] + badge_plus()
    return ICONS


if __name__ == "__main__":
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "CadRibbon", "icons")
    for pal_name, pal in PALETTES.items():
        globals().update(pal)
        icons = make_icons()
        out = os.path.join(base, pal_name)
        os.makedirs(out, exist_ok=True)
        for name, body in icons.items():
            with open(os.path.join(out, name + ".svg"), "w") as f:
                f.write(svg(body))
        print(len(icons), "ikon ->", os.path.normpath(out))
