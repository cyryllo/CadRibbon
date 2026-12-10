# -*- coding: utf-8 -*-
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
"""Zestaw ikon CadRibbon (wersja 2): każda ikona opisana raz jako kształty z rolami,
styl (A „Kontur”, B „Bryła 3D”, C „Kafelek”) i motyw (light/dark) decydują o wyglądzie.

Role kształtów:
  <rodzaj>.<ściana>  – bryły w rzucie izometrycznym: rodzaj body/add/cut/datum/tool/stock,
                       ściana top/left/right albo flat (kształt płaski)
  sketch, point, con, arrow, accent, path, joint, edge, axis, comp, badge, glyph
"""

import math

C30 = math.cos(math.radians(30))


# --------------------------------------------------------------------------- #
# geometria
# --------------------------------------------------------------------------- #
def P(x, y, z, o=(12, 12), s=1.0):
    """Rzut izometryczny: oś X w prawo-dół, Y w lewo-dół, Z w górę."""
    return (round(o[0] + (x - y) * C30 * s, 2), round(o[1] + (x + y) * 0.5 * s - z * s, 2))


def poly(points, role, **kw):
    return dict(t="poly", pts=points, role=role, **kw)


def path(d, role, **kw):
    return dict(t="path", d=d, role=role, **kw)


def line(x1, y1, x2, y2, role, **kw):
    return dict(t="line", pts=[(x1, y1), (x2, y2)], role=role, **kw)


def pline(points, role, **kw):
    return dict(t="pline", pts=points, role=role, **kw)


def circle(cx, cy, r, role, **kw):
    return dict(t="circle", c=(cx, cy), r=r, role=role, **kw)


def ellipse(cx, cy, rx, ry, role, **kw):
    return dict(t="ellipse", c=(cx, cy), rx=rx, ry=ry, role=role, **kw)


def arrow(x1, y1, x2, y2, role="arrow", head=2.6, **kw):
    return dict(t="arrow", pts=[(x1, y1), (x2, y2)], role=role, head=head, **kw)


def box(x, y, z, dx, dy, dz, kind="body", o=(12, 12), s=1.0, faces=("left", "right", "top")):
    p = lambda a, b, c: P(a, b, c, o, s)  # noqa: E731
    out = []
    if "left" in faces:  # ściana y = y+dy
        out.append(poly([p(x, y + dy, z), p(x + dx, y + dy, z), p(x + dx, y + dy, z + dz), p(x, y + dy, z + dz)],
                        kind + ".left"))
    if "right" in faces:  # ściana x = x+dx
        out.append(poly([p(x + dx, y, z), p(x + dx, y + dy, z), p(x + dx, y + dy, z + dz), p(x + dx, y, z + dz)],
                        kind + ".right"))
    if "top" in faces:
        out.append(poly([p(x, y, z + dz), p(x + dx, y, z + dz), p(x + dx, y + dy, z + dz), p(x, y + dy, z + dz)],
                        kind + ".top"))
    return out


def iso_ellipse(cx, cy, r, role, s=1.0, **kw):
    """Okrąg poziomy w rzucie izometrycznym."""
    return ellipse(cx, cy, round(1.2247 * r * s, 2), round(0.7071 * r * s, 2), role, **kw)


def badge_plus(role="badge"):
    return [circle(18.2, 18.2, 4.6, role), line(18.2, 15.9, 18.2, 20.5, "glyph"), line(15.9, 18.2, 20.5, 18.2, "glyph")]


def badge_play():
    return [circle(18.2, 18.2, 4.6, "badge"), poly([(16.9, 16.0), (16.9, 20.4), (20.6, 18.2)], "glyph.fill")]


# --------------------------------------------------------------------------- #
# ikony: nazwa -> (podpis, kategoria, kształty)
# --------------------------------------------------------------------------- #
def make_icons():
    I = {}

    # --- bryła ---------------------------------------------------------------
    o = (12, 12.5)
    I["pad"] = ("Wyciągnięcie", "create",
                [pline([P(0, 8, 0, o), P(8, 8, 0, o), P(8, 0, 0, o)], "sketch")] + box(0, 0, 0, 8, 8, 6, "add", o)
                + [arrow(*P(4, 4, 6, o), P(4, 4, 6, o)[0], 1.2, "accent.over", 2.8)])
    o = (12, 10.2)
    x0, x1, z0 = 2.0, 9.0, 1.2
    I["pocket"] = ("Wycięcie", "modify",
                   box(0, 0, 0, 11, 11, 5, "body", o)
                   + [poly([P(x0, x0, z0, o), P(x1, x0, z0, o), P(x1, x1, z0, o), P(x0, x1, z0, o)], "cut.top"),
                      poly([P(x0, x0, z0, o), P(x0, x1, z0, o), P(x0, x1, 5, o), P(x0, x0, 5, o)], "cut.right"),
                      poly([P(x0, x0, z0, o), P(x1, x0, z0, o), P(x1, x0, 5, o), P(x0, x0, 5, o)], "cut.left"),
                      poly([P(x0, x0, 5, o), P(x1, x0, 5, o), P(x1, x1, 5, o), P(x0, x1, 5, o)], "cut.rim"),
                      arrow(P(5.5, 5.5, 5, o)[0], 0.6, *P(5.5, 5.5, 2.4, o), "cut.arrow", 2.8)])
    I["revolve"] = ("Obrót", "create",
                    [path("M2 6.5 A5.2 2 0 0 1 12.4 6.5 V17.5 A5.2 2 0 0 1 2 17.5 Z", "add.ghost"),
                     poly([(7.2, 6.5), (12.4, 6.5), (12.4, 17.5), (7.2, 17.5)], "add.flat"),
                     line(7.2, 2.5, 7.2, 21.5, "axis"),
                     path("M15.2 12.4 A8 3 0 0 1 0.9 13.2", "accent"),
                     pline([(3.3, 11.6), (0.9, 13.2), (3.4, 14.8)], "accent")])
    I["loft"] = ("Przejście (Loft)", "create",
                 [path("M4.6 18 L8.4 6.2 L15.6 6.2 L19.4 18 A7.4 2.7 0 0 1 4.6 18 Z", "add.ghost"),
                  ellipse(12, 18, 7.4, 2.7, "sketch"),
                  poly([(8.4, 6.2), (12, 4.2), (15.6, 6.2), (12, 8.2)], "sketch", fill=True),
                  line(4.6, 18, 8.4, 6.2, "edge.thin"), line(19.4, 18, 15.6, 6.2, "edge.thin")])
    o = (12, 9)
    I["hole"] = ("Otwór", "create",
                 box(0, 0, 0, 11, 11, 3.6, "body", o)
                 + [iso_ellipse(*P(5.5, 5.5, 3.6, o), 2.6, "cut.left"),
                    path("M%.2f %.2f A3.18 1.84 0 0 0 %.2f %.2f" % (P(5.5, 5.5, 3.6, o)[0] - 3.18, P(5.5, 5.5, 3.6, o)[1],
                                                                  P(5.5, 5.5, 3.6, o)[0] + 3.18, P(5.5, 5.5, 3.6, o)[1]),
                         "cut.edge"),
                    arrow(P(5.5, 5.5, 3.6, o)[0], 0.6, P(5.5, 5.5, 3.6, o)[0], P(5.5, 5.5, 3.6, o)[1] - 2.6, "accent.over")])
    I["fillet"] = ("Zaokrąglenie", "modify",
                   [path("M4 20 V11 A7 7 0 0 1 11 4 H20 V20 Z", "body.flat"),
                    path("M4 11 A7 7 0 0 1 11 4", "edge")])
    I["chamfer"] = ("Fazowanie", "modify",
                    [path("M4 20 V10.5 L10.5 4 H20 V20 Z", "body.flat"), line(4, 10.5, 10.5, 4, "edge")])
    o = (12, 9.5)
    a, b, w = 1.5, 9.5, 11
    I["shell"] = ("Skorupa", "modify",
                  box(0, 0, 0, w, w, 7, "body", o)
                  + [poly([P(a, a, 1.6, o), P(b, a, 1.6, o), P(b, b, 1.6, o), P(a, b, 1.6, o)], "cut.top"),
                     poly([P(a, a, 1.6, o), P(a, b, 1.6, o), P(a, b, 7, o), P(a, a, 7, o)], "cut.right"),
                     poly([P(a, a, 1.6, o), P(b, a, 1.6, o), P(b, a, 7, o), P(a, a, 7, o)], "cut.left"),
                     poly([P(a, a, 7, o), P(b, a, 7, o), P(b, b, 7, o), P(a, b, 7, o)], "cut.rim")])
    o = (12, 13.5)
    I["datum_plane"] = ("Płaszczyzna pomocnicza", "construct",
                        [poly([P(0, 0, 0, o), P(11, 0, 0, o), P(11, 11, 0, o), P(0, 11, 0, o)], "datum.flat")]
                        + [line(*P(0, 0, 0, o), *P(11, 0, 0, o), "datum.edge")]
                        + [arrow(*P(5.5, 5.5, 0, o), P(5.5, 5.5, 0, o)[0], 2.0, "datum.arrow")])
    o = (11.5, 10.5)
    I["component_new"] = ("Nowy komponent", "create",
                          [path("M4.5 2.5 H19.5 A2 2 0 0 1 21.5 4.5 V19.5 A2 2 0 0 1 19.5 21.5 H4.5 "
                                "A2 2 0 0 1 2.5 19.5 V4.5 A2 2 0 0 1 4.5 2.5 Z", "comp")]
                          + box(0, 0, 0, 6.5, 6.5, 5, "body", o) + badge_plus())

    # --- szkic ---------------------------------------------------------------
    o = (12.5, 13)
    I["sketch"] = ("Utwórz szkic", "sketch",
                   [poly([P(0, 0, 0, o), P(11, 0, 0, o), P(11, 11, 0, o), P(0, 11, 0, o)], "sheet"),
                    poly([P(2.5, 3, 0, o), P(8.5, 3, 0, o), P(8.5, 8, 0, o), P(2.5, 8, 0, o)], "sketch"),
                    path("M14.6 9.6 L20.2 3.2 L22 4.9 L16.3 11.2 L14 11.9 Z", "tool.flat"),
                    line(19.2, 4.4, 20.9, 6.0, "edge.thin")])
    I["sk_line"] = ("Linia", "sketch",
                    [line(5, 19, 19, 5, "sketch"), circle(5, 19, 1.6, "point"), circle(19, 5, 1.6, "point")])
    I["sk_circle"] = ("Okrąg", "sketch",
                      [circle(12, 12, 7.6, "sketch"), circle(12, 12, 1.4, "point"),
                       line(12, 12, 17.4, 6.6, "con.thin")])
    I["sk_rect"] = ("Prostokąt", "sketch",
                    [poly([(4, 6), (20, 6), (20, 18), (4, 18)], "sketch")]
                    + [circle(x, y, 1.5, "point") for x, y in ((4, 6), (20, 6), (4, 18), (20, 18))])
    I["c_coincident"] = ("Zbieżność", "constraint",
                         [line(3.5, 19, 12, 11.5, "sketch"), line(12, 11.5, 20.5, 16, "sketch"),
                          circle(12, 11.5, 3.0, "con.mark")])
    I["c_dimension"] = ("Wymiar", "constraint",
                        [line(5, 18, 19, 18, "sketch"), circle(5, 18, 1.4, "point"), circle(19, 18, 1.4, "point"),
                         line(5, 15.5, 5, 6, "con.thin"), line(19, 15.5, 19, 6, "con.thin"),
                         arrow(12, 9, 5.6, 9, "con", 2.2), arrow(12, 9, 18.4, 9, "con", 2.2)])
    I["measure"] = ("Pomiar", "inspect",
                    [poly([(2.5, 15.8), (15.8, 2.5), (21.5, 8.2), (8.2, 21.5)], "tool.flat")]
                    + [line(2.5 + 13.3 * t, 15.8 - 13.3 * t, 2.5 + 13.3 * t + L * 0.707, 15.8 - 13.3 * t + L * 0.707,
                            "edge.thin") for t, L in ((0.2, 2.2), (0.35, 3.4), (0.5, 2.2), (0.65, 3.4), (0.8, 2.2))])

    # --- CAM -------------------------------------------------------------------
    o = (12, 12)
    I["cam_job"] = ("Nowe zadanie (Job)", "cam",
                    box(-1, -1, 0, 13, 13, 8, "stock", (12, 10.5))
                    + box(2, 2, 0, 7, 7, 4.5, "body", (12, 10.5))
                    + [arrow(*P(-1, -1, 0, (12, 10.5)), P(4, -1, 0, (12, 10.5))[0], P(4, -1, 0, (12, 10.5))[1],
                             "axis.x", 1.8),
                       arrow(*P(-1, -1, 0, (12, 10.5)), P(-1, 4, 0, (12, 10.5))[0], P(-1, 4, 0, (12, 10.5))[1],
                             "axis.y", 1.8),
                       arrow(*P(-1, -1, 0, (12, 10.5)), P(-1, -1, 0, (12, 10.5))[0], P(-1, -1, 0, (12, 10.5))[1] - 5,
                             "axis.z", 1.8)])
    I["cam_profile"] = ("Profil", "cam",
                        [path("M8 7 H16 A3 3 0 0 1 19 10 V15 A3 3 0 0 1 16 18 H8 A3 3 0 0 1 5 15 V10 A3 3 0 0 1 8 7 Z",
                              "body.flat"),
                         path("M8 3.6 H16 A6.4 6.4 0 0 1 22.4 10 V15 A6.4 6.4 0 0 1 16 21.4 H8 A6.4 6.4 0 0 1 1.6 15 "
                              "V10 A6.4 6.4 0 0 1 8 3.6", "path"),
                         circle(1.6, 12.5, 2.3, "tool.flat"), circle(1.6, 12.5, 0.6, "point")])
    I["cam_pocket"] = ("Obróbka kieszeni", "cam",
                       [path("M3 4 H21 V20 H3 Z M6 7 V17 H18 V7 Z", "body.flat", evenodd=True),
                        pline([(7.5, 8.5), (16.5, 8.5), (16.5, 15.5), (9, 15.5), (9, 10.3), (14.8, 10.3), (14.8, 13.7),
                               (10.8, 13.7)], "path"),
                        circle(10.8, 13.7, 1.6, "tool.flat")])
    I["cam_drill"] = ("Wiercenie", "cam",
                      [path("M2.5 15 H9.4 V21 H2.5 Z M14.6 15 H21.5 V21 H14.6 Z", "body.flat"),
                       path("M9.6 2.5 H14.4 V5 H9.6 Z", "tool.flat"),
                       path("M9.8 5 H14.2 V10.8 L12 13.6 L9.8 10.8 Z", "tool.flat"),
                       line(10, 6.5, 14, 8, "edge.thin"), line(10, 8.8, 14, 10.3, "edge.thin"),
                       arrow(18.5, 4, 18.5, 11, "accent", 2.2)])
    I["cam_simulate"] = ("Symulator CAM", "cam",
                         [path("M2.5 18.5 C5 10, 9 16, 11 9 S 16 3, 20.5 5", "path"),
                          circle(11, 9, 2.4, "tool.flat")] + badge_play())
    I["cam_post"] = ("Generuj program (G-code)", "cam",
                     [path("M5 2.5 H14 L19 7.5 V21.5 H5 Z", "file"), path("M14 2.5 V7.5 H19", "edge.thin"),
                      line(7.5, 11, 15, 11, "path"), line(7.5, 14, 13, 14, "path"), line(7.5, 17, 16, 17, "path")])

    # --- złożenia ----------------------------------------------------------------
    o = (10.5, 13)
    I["insert"] = ("Wstaw komponent", "assembly",
                       [path("M2.5 7 V19.5 A2 2 0 0 0 4.5 21.5 H17 A2 2 0 0 0 19 19.5 V14", "comp")]
                       + box(0, 0, 0, 6.5, 6.5, 5, "body", o)
                       + [arrow(21, 2, 14.8, 8.2, "accent", 2.6)])
    I["joint_revolute"] = ("Złącze obrotowe", "assembly",
                           [path("M4 11 H12 A3 3 0 0 1 12 17 H4 A3 3 0 0 1 4 11 Z", "body.flat"),
                            path("M9.88 11.88 L16.38 5.38 A3 3 0 0 1 20.62 9.62 L14.12 16.12 A3 3 0 0 1 9.88 11.88 Z",
                                 "add.flat"),
                            circle(12, 14, 2.2, "joint.mark"),
                            path("M17.72 17.3 A6.6 6.6 0 0 1 8.7 19.72", "joint"),
                            pline([(11.56, 19.18), (8.7, 19.72), (9.66, 22.47)], "joint")])
    I["joint_fixed"] = ("Złącze stałe", "assembly",
                        [poly([(2.5, 7), (11, 7), (11, 17), (2.5, 17)], "body.flat"),
                         poly([(13, 7), (21.5, 7), (21.5, 17), (13, 17)], "add.flat"),
                         circle(12, 12, 3.2, "joint.mark"), line(12, 10.4, 12, 13.6, "glyph"),
                         line(10.4, 12, 13.6, 12, "glyph")])
    I["joint_slider"] = ("Złącze przesuwne", "assembly",
                         [poly([(2, 15), (22, 15), (22, 18.5), (2, 18.5)], "body.flat"),
                          poly([(8, 8.5), (16, 8.5), (16, 15), (8, 15)], "add.flat"),
                          arrow(12, 4.5, 21, 4.5, "joint", 2.2), arrow(12, 4.5, 3, 4.5, "joint", 2.2)])
    from iconset_more import more
    return more(I)


SAMPLE = ["component_new", "sketch", "pad", "pocket", "revolve", "loft", "hole", "fillet", "chamfer", "shell",
          "datum_plane", "sk_line", "sk_circle", "sk_rect", "c_coincident", "c_dimension", "measure",
          "cam_job", "cam_profile", "cam_pocket", "cam_drill", "cam_simulate", "cam_post",
          "insert", "joint_revolute", "joint_fixed", "joint_slider"]

# --------------------------------------------------------------------------- #
# style
# --------------------------------------------------------------------------- #
PAL = {
    "light": dict(base="#2b3747", blue="#2563eb", red="#dc2626", amber="#d97706", green="#16a34a",
                  magenta="#c026d3", bg="#ffffff"),
    "dark": dict(base="#d3dbe5", blue="#60a5fa", red="#f87171", amber="#fbbf24", green="#4ade80",
                 magenta="#e879f9", bg="#2b3038"),
}

FACES = {  # (top, left, right, flat) dla rodzaju bryły
    "A": {
        "light": {"body": ("#ffffff", "#eef2f6", "#dde3ea", "#eef2f6"), "add": ("#dbeafe", "#bfdbfe", "#93c5fd", "#dbeafe"),
                  "cut": ("#fee2e2", "#fecaca", "#fca5a5", "#fee2e2"), "tool": ("#ffffff", "#eef2f6", "#dde3ea", "#f1f5f9"),
                  "stock": ("none", "none", "none", "none"), "datum": ("#fef3c7",) * 4},
        "dark": {"body": ("#3a424e", "#333a45", "#2b313a", "#353d48"), "add": ("#1e3a8a", "#1d3375", "#172a5e", "#1e3a8a"),
                 "cut": ("#7f1d1d", "#6b1a1a", "#571515", "#7f1d1d"), "tool": ("#3a424e", "#333a45", "#2b313a", "#3f4753"),
                 "stock": ("none", "none", "none", "none"), "datum": ("#5c4512",) * 4},
    },
    "B": {
        "light": {"body": ("#eef2f6", "#c3cdd9", "#97a6b8", "#c3cdd9"), "add": ("#bfdbfe", "#60a5fa", "#2563eb", "#60a5fa"),
                  "cut": ("#fecaca", "#f87171", "#dc2626", "#f87171"), "tool": ("#f1f5f9", "#cbd5e1", "#94a3b8", "#cbd5e1"),
                  "stock": ("none", "none", "none", "none"), "datum": ("#fcd34d",) * 4},
        "dark": {"body": ("#c3cdd9", "#8e9db0", "#67778b", "#8e9db0"), "add": ("#93c5fd", "#3b82f6", "#1d4ed8", "#3b82f6"),
                 "cut": ("#fca5a5", "#ef4444", "#b91c1c", "#ef4444"), "tool": ("#e2e8f0", "#a7b4c4", "#7d8da1", "#a7b4c4"),
                 "stock": ("none", "none", "none", "none"), "datum": ("#fbbf24",) * 4},
    },
}

TILES = {"create": "#2563eb", "modify": "#7c3aed", "construct": "#d97706", "sketch": "#0e7490",
         "constraint": "#c2410c", "inspect": "#0f766e", "cam": "#be123c", "assembly": "#15803d", "file": "#475569"}

FACE_INDEX = {"top": 0, "left": 1, "right": 2, "flat": 3, "ghost": 3, "rim": 0}


def _fmt(pts):
    return " ".join("%s,%s" % p for p in pts)


def _arrow_head(p1, p2, size):
    (x1, y1), (x2, y2) = p1, p2
    L = math.hypot(x2 - x1, y2 - y1) or 1
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    a = (round(x2 - ux * size - uy * size * 0.85, 2), round(y2 - uy * size + ux * size * 0.85, 2))
    b = (round(x2 - ux * size + uy * size * 0.85, 2), round(y2 - uy * size - ux * size * 0.85, 2))
    return [a, (x2, y2), b]


def style_attrs(style, theme, shape, category):
    """(fill, stroke, width, extra) dla kształtu w danym stylu."""
    c = PAL[theme]
    role = shape["role"]
    kind, _, part = role.partition(".")
    tile = style == "C"
    W = 1.55 if style == "A" else 1.25

    if tile:  # biały znak na kafelku
        white = "#ffffff"
        if kind in ("body", "add", "tool", "stock", "datum", "file") or role == "sheet":
            alpha = {"top": 1, "left": .8, "right": .6, "flat": .9, "ghost": .3, "rim": 1, "edge": 1}.get(part, .9)
            if kind == "stock":
                return "none", white, 1.1, 'stroke-dasharray="2 1.6" stroke-opacity=".85"'
            if kind == "datum":
                return white, white, 1.1, 'fill-opacity=".45"'
            if role == "sheet":
                return white, "none", 0, 'fill-opacity=".35"'
            return white, "rgba(0,0,0,.28)" if kind != "file" else white, 0.8, 'fill-opacity="%s"' % alpha
        if kind == "cut":
            if part == "edge":
                return "none", "rgba(0,0,0,.35)", 0.9, ""
            return "#000000", "none", 0, 'fill-opacity="%s"' % {"top": .45, "left": .32, "right": .22, "rim": 0}.get(part, .35)
        if role in ("glyph",):
            return "none", category_color(category), 1.8, ""
        if role == "glyph.fill":
            return category_color(category), "none", 0, ""
        if kind == "badge":
            return white, category_color(category), 1.2, ""
        if role == "point":
            return white, "none", 0, ""
        if role == "con.mark" or role == "joint.mark":
            return "#fde68a", "none", 0, ""
        dash = 'stroke-dasharray="2.2 1.8"' if kind in ("axis", "comp") else ""
        width = {"edge": 2.4, "edge.thin": 1.0, "con.thin": 1.0}.get(role, 1.8)
        return "none", white, width, dash

    faces = FACES[style][theme]
    if kind in faces and part in FACE_INDEX:
        fill = faces[kind][FACE_INDEX[part]]
        if part == "rim":
            return "none", c["red"] if style == "A" else ("#7f1d1d" if theme == "light" else "#fecaca"), 1.0, ""
        stroke = {"body": c["base"], "add": c["blue"], "cut": c["red"], "tool": c["base"], "stock": c["base"],
                  "datum": c["amber"]}[kind]
        extra = ""
        if style == "B":
            stroke = "#1e293b" if theme == "light" else "#0f172a"
            extra = 'stroke-opacity=".55"'
            if kind == "datum":
                stroke, extra = "#b45309", 'fill-opacity=".8"'
        if part == "ghost":
            return fill, "none", 0, 'fill-opacity=".45"'
        if kind == "stock":
            return "none", c["base"], 1.0, 'stroke-dasharray="2 1.6" stroke-opacity=".7"'
        if kind == "datum" and style == "A":
            extra = 'fill-opacity=".9"'
        width = (1.0 if kind == "cut" else W) if style == "A" else 0.9
        return fill, stroke, width, extra
    if kind == "cut" and part == "edge":
        return "none", c["red"], 1.1, ""
    over = "#f1f5f9" if theme == "dark" else None  # strzałki na bryłach: w ciemnym motywie jasne
    if role == "cut.arrow":
        return "none", over or c["red"], 2.3, ""
    if role == "accent.over":
        return "none", over or c["blue"], 2.1, ""
    extra_roles = {
        "outline": ("none", "#1e293b" if theme == "light" else "#0f172a", 0.9, 'stroke-opacity=".55"'),
        "cut.band": ("none", c["red"], 2.6, ""),
        "tube.outer": ("none", "#1e3a8a" if theme == "light" else "#0b1a3d", 6.4, ""),
        "tube.inner": ("none", "#60a5fa" if theme == "light" else "#3b82f6", 4.2, ""),
        "coil.back": ("none", c["blue"], 1.5, 'stroke-opacity=".45"'),
        "coil.front": ("none", c["blue"], 2.3, ""),
        "datum.dot": (c["amber"], "none", 0, ""),
        "datum.line": ("none", c["amber"], 2.1, ""),
        "datum.end": (PAL[theme]["bg"], c["amber"], 1.6, ""),
        "datum.edge.thick": ("none", c["amber"], 2.0, ""),
        "link": ("none", c["blue"], 2.2, ""),
        "tray": ("none", c["base"], 2.0, ""),
        "sun": (c["amber"], "none", 0, ""),
        "lock": ("#fcd34d" if theme == "light" else "#b45309", c["amber"], 1.4, ""),
        "lock.hole": (c["amber"] if theme == "light" else "#fde68a", "none", 0, ""),
        "con.mark.line": ("none", c["amber"], 2.4, ""),
        "con.dash": ("none", c["amber"], 1.1, 'stroke-dasharray="2 1.7"'),
        "point.open": (PAL[theme]["bg"], c["base"], 1.2, ""),
        "sketch.dot": (c["blue"], "none", 0, ""),
        "sketch.thin": ("none", c["base"], 1.4, 'stroke-opacity=".7"'),
        "sketch.dash": ("none", c["blue"], 1.6, 'stroke-dasharray="2.4 1.8"'),
        "projected": ("none", c["magenta"], 2.1, ""),
        "construction": ("none", c["blue"], 1.8, 'stroke-dasharray="3 2"'),
        "cut.dash": ("none", c["red"], 1.8, 'stroke-dasharray="2.2 1.8"'),
        "cut.line": ("none", c["red"], 2.0, ""),
        "accent.fill": (c["blue"], "none", 0, ""),
        "rec": (c["red"], "none", 0, ""),
        "edge.thick": ("none", c["base"], 1.8, ""),
        "arrow.bold": ("none", c["base"], 2.1, ""),
        "lens": ("none", c["base"], 1.9, ""),
        "lens.fill": ("#93c5fd" if theme == "light" else "#1e40af", c["base"], 1.5, ""),
        "ok": (c["green"], PAL[theme]["bg"], 1.3, ""),
        "ok.line": ("none", c["green"], 2.2, ""),
        "path": ("none", c["magenta"], 1.1, ""),
        "path.back": ("none", c["magenta"], 1.0, 'stroke-opacity=".45"'),
        "path.thick": ("none", c["magenta"], 1.8, ""),
        "body.thick": ("none", c["base"], 2.6, ""),
        "sphere": ("#c3cdd9" if theme == "light" else "#8e9db0", "#1e293b" if theme == "light" else "#0f172a", 0.9, ""),
        "joint.line": ("none", c["green"], 2.2, ""),
        "badge.gray": ("#64748b" if theme == "light" else "#94a3b8", PAL[theme]["bg"], 1.3, ""),
        "accent.dot": (c["blue"], PAL[theme]["bg"], 1.0, ""),
        "force": ("none", c["red"], 2.1, ""),  # FEM: siły i obciążenia
        "accent.thin": ("none", c["blue"], 1.0, ""),
        "res.red": ("#ef4444", "none", 0, ""),  # FEM: mapa wyników
        "res.yellow": ("#facc15", "none", 0, ""),
        "res.green": ("#22c55e", "none", 0, ""),
        "res.blue": ("#3b82f6", "none", 0, ""),
    }
    if role in extra_roles:
        return extra_roles[role]
    if role == "sheet":
        return (FACES[style][theme]["body"][0] if style == "A" else FACES[style][theme]["body"][1]), \
            c["base"], 0.9 if style == "B" else 1.1, 'stroke-opacity=".5"'
    if role == "point":
        return c["base"], "none", 0, ""
    if role == "file":
        return FACES[style][theme]["body"][0], c["base"], W, ""
    colors = {"sketch": c["blue"], "con": c["amber"], "arrow": c["base"], "accent": c["blue"], "path": c["magenta"],
              "joint": c["green"], "edge": c["blue"], "axis": c["amber"], "comp": c["blue"], "datum": c["amber"],
              "glyph": "#ffffff", "badge": c["blue"]}
    if role in ("con.mark", "joint.mark"):
        col = c["amber"] if kind == "con" else c["green"]
        return col, PAL[theme]["bg"], 1.2, ""
    if role == "badge":
        return c["blue"], PAL[theme]["bg"], 1.3, ""
    if role == "glyph":
        return "none", "#ffffff", 1.8, ""
    if role == "glyph.fill":
        return "#ffffff", "none", 0, ""
    if kind == "axis":
        col = {"x": "#dc2626", "y": "#16a34a", "z": c["blue"]}.get(part, c["amber"])
        if part:
            return "none", col, 1.4, ""
        return "none", col, 1.2, 'stroke-dasharray="2.2 1.8"'
    width = {"edge": 2.6, "edge.thin": 1.0, "con.thin": 1.0, "datum.edge": 1.6}.get(role, 1.8 if style == "A" else 1.9)
    col = colors.get(kind, c["base"])
    if role == "edge.thin":
        col = c["base"]
    if role == "datum.arrow":
        col = c["amber"]
    if role == "con.thin":
        col = c["amber"]
    dash = 'stroke-dasharray="2.4 1.8"' if kind == "comp" else ""
    fill = "none"
    if shape.get("fill") and kind == "sketch":
        fill = FACES[style][theme]["add"][0]
    return fill, col, width, dash


def category_color(category):
    return TILES.get(category, "#475569")


def render(name, style, theme, icons=None):
    icons = icons or make_icons()
    label, category, shapes = icons[name]
    out = []
    if style == "C":
        out.append('<rect x="0.8" y="0.8" width="22.4" height="22.4" rx="5.2" fill="%s"/>' % category_color(category))
        out.append('<g transform="translate(12 12) scale(.78) translate(-12 -12)">')
    for sh in shapes:
        fill, stroke, width, extra = style_attrs(style, theme, sh, category)
        if sh.get("nostroke"):
            stroke, width = "none", 0
        if sh.get("ghost"):  # półprzezroczysty – bez dublowania atrybutu (zepsuty XML nie wczyta się w Qt)
            import re
            extra = re.sub(r'\s*fill-opacity="[^"]*"', "", extra) + ' fill-opacity=".55"'
        common = 'fill="%s" stroke="%s" stroke-width="%s" %s' % (fill, stroke, width, extra)
        if sh.get("evenodd"):
            common += ' fill-rule="evenodd"'
        t = sh["t"]
        if t == "poly":
            out.append('<polygon points="%s" %s/>' % (_fmt(sh["pts"]), common))
        elif t == "path":
            out.append('<path d="%s" %s/>' % (sh["d"], common))
        elif t == "line":
            (x1, y1), (x2, y2) = sh["pts"]
            out.append('<line x1="%s" y1="%s" x2="%s" y2="%s" %s/>' % (x1, y1, x2, y2, common))
        elif t == "pline":
            out.append('<polyline points="%s" %s/>' % (_fmt(sh["pts"]), common.replace('fill="%s"' % fill, 'fill="none"')))
        elif t == "circle":
            out.append('<circle cx="%s" cy="%s" r="%s" %s/>' % (sh["c"][0], sh["c"][1], sh["r"], common))
        elif t == "ellipse":
            out.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" %s/>' % (sh["c"][0], sh["c"][1], sh["rx"], sh["ry"], common))
        elif t == "arrow":
            p1, p2 = sh["pts"]
            out.append('<line x1="%s" y1="%s" x2="%s" y2="%s" fill="none" stroke="%s" stroke-width="%s" %s/>'
                       % (p1[0], p1[1], p2[0], p2[1], stroke, width, extra))
            out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%s"/>'
                       % (_fmt(_arrow_head(p1, p2, sh["head"])), stroke, width))
    if style == "C":
        out.append("</g>")
    return "".join(out)


def svg(name, style, theme, icons=None, size=None):
    attrs = ' width="%d" height="%d"' % (size, size) if size else ""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"%s stroke-linecap="round" '
            'stroke-linejoin="round">%s</svg>' % (attrs, render(name, style, theme, icons)))
