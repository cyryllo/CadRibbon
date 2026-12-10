# -*- coding: utf-8 -*-
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
"""Ikony CAM (wersja 2): ten sam rzut izometryczny co Part Design.
Wspólny język: szary blok (półfabrykat), stalowe narzędzie (frez / wiertło / frez V),
fioletowa ścieżka narzędzia na powierzchni bloku, czerwony materiał usunięty."""

import math

from iconkit import P, arrow, badge_plus, box, circle, line, path, pline, poly
from iconset_more import cyl, doc


def ipath(points, o, role, closed=False, **kw):
    """Ścieżka przez punkty 3D (rzutowane)."""
    pp = [P(x, y, z, o) for x, y, z in points]
    d = "M%s %s " % pp[0] + " ".join("L%s %s" % p for p in pp[1:]) + (" Z" if closed else "")
    return path(d, role, **kw)


def rrect(x0, y0, x1, y1, z, r, n=5):
    """Zaokrąglony prostokąt w płaszczyźnie XY (punkty 3D)."""
    pts = []
    corners = ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180))
    for cx, cy, a0 in corners:
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    return pts


def endmill(x, y, z, o, r=1.5, h=4.2, shank=3.0, kind="tool"):
    """Frez walcowy stojący na (x, y, z): część skrawająca z rowkami + chwyt."""
    out = cyl(r, h, kind, o, x, y, z) + cyl(r * 0.8, shank, kind, o, x, y, z + h)
    cb = P(x, y, z, o)
    rx, ry = 1.2247 * r, 0.7071 * r
    for k in (0.0, 0.45):  # dwa rowki (linie skośne na przedniej części)
        y0 = cb[1] + ry * 0.9 - k * h
        out.append(line(round(cb[0] - rx * 0.75, 2), round(y0, 2), round(cb[0] + rx * 0.75, 2), round(y0 - h * 0.42, 2),
                        "edge.thin"))
    return out


def drill(x, y, z, o, r=1.3, h=5.0, shank=2.6):
    """Wiertło: stożkowy czubek w (x, y, z), część robocza i chwyt."""
    tip = P(x, y, z, o)
    cb = P(x, y, z + 1.6, o)
    rx, ry = round(1.2247 * r, 2), round(0.7071 * r, 2)
    cone = path("M%s %s L%s %s A%s %s 0 0 0 %s %s Z" % (cb[0] - rx, cb[1], tip[0], tip[1], rx, ry, cb[0] + rx, cb[1]),
                "tool.left")
    return [cone] + cyl(r, h, "tool", o, x, y, z + 1.6)[:-1] + cyl(r * 0.85, shank, "tool", o, x, y, z + 1.6 + h) + [
        line(round(cb[0] - rx * 0.7, 2), round(cb[1] + ry * 0.5, 2), round(cb[0] + rx * 0.7, 2), round(cb[1] - h * 0.45, 2),
             "edge.thin"),
        line(round(cb[0] - rx * 0.7, 2), round(cb[1] + ry * 0.5 - h * 0.5, 2), round(cb[0] + rx * 0.7, 2),
             round(cb[1] - h * 0.95, 2), "edge.thin")]


def vbit(x, y, z, o, r=1.8, h=3.0, shank=2.6):
    """Frez V: stożek ostrzem w dół w (x, y, z) + chwyt."""
    tip = P(x, y, z, o)
    top = P(x, y, z + h, o)
    rx, ry = round(1.2247 * r, 2), round(0.7071 * r, 2)
    cone_l = path("M%s %s L%s %s L%s %s Z" % (top[0] - rx, top[1], tip[0], tip[1], top[0], top[1] + ry), "tool.left",
                  nostroke=True)
    cone_r = path("M%s %s L%s %s L%s %s Z" % (top[0], top[1] + ry, tip[0], tip[1], top[0] + rx, top[1]), "tool.right",
                  nostroke=True)
    outline = path("M%s %s L%s %s L%s %s" % (top[0] - rx, top[1], tip[0], tip[1], top[0] + rx, top[1]), "outline")
    return [cone_l, cone_r, outline] + cyl(r * 0.75, shank, "tool", o, x, y, z + h)


def pocket_cut(x0, y0, x1, y1, z_top, z_floor, o):
    """Kieszeń w bloku: dno i dwie dalsze ściany (bliższe zasłania bryła)."""
    return [poly([P(x0, y0, z_floor, o), P(x1, y0, z_floor, o), P(x1, y1, z_floor, o), P(x0, y1, z_floor, o)], "cut.top"),
            poly([P(x0, y0, z_floor, o), P(x0, y1, z_floor, o), P(x0, y1, z_top, o), P(x0, y0, z_top, o)], "cut.right"),
            poly([P(x0, y0, z_floor, o), P(x1, y0, z_floor, o), P(x1, y0, z_top, o), P(x0, y0, z_top, o)], "cut.left"),
            poly([P(x0, y0, z_top, o), P(x1, y0, z_top, o), P(x1, y1, z_top, o), P(x0, y1, z_top, o)], "cut.rim")]


def stock(o, w=12, d=12, h=4, kind="body"):
    return box(0, 0, 0, w, d, h, kind, o)


def play_badge(color_role="badge"):
    return [circle(18.4, 18.4, 4.6, color_role), poly([(17.1, 16.2), (17.1, 20.6), (20.8, 18.4)], "glyph.fill")]


def cam_icons(I):
    T = 4  # wysokość bloku
    o = (12, 11.5)  # blok 12x12x4: górna ściana mniej więcej w środku ikony

    # ---- konfiguracja --------------------------------------------------------
    oj = (12, 10.5)
    I["cam_job"] = ("Nowe zadanie (Job)", "cam",
                    box(-1, -1, 0, 13, 13, 7, "stock", oj) + box(2, 2, 0, 7, 7, 4, "body", oj)
                    + [arrow(*P(-1, -1, 0, oj), *P(3.5, -1, 0, oj), "axis.x", 1.7),
                       arrow(*P(-1, -1, 0, oj), *P(-1, 3.5, 0, oj), "axis.y", 1.7),
                       arrow(*P(-1, -1, 0, oj), *P(-1, -1, 4.5, oj), "axis.z", 1.7)])
    I["cam_workplane"] = ("Płaszczyzna robocza", "cam",
                          stock((12, 13.5), h=2.5)
                          + [poly([P(-1, -1, 5.5, (12, 13.5)), P(13, -1, 5.5, (12, 13.5)), P(13, 13, 5.5, (12, 13.5)),
                                   P(-1, 13, 5.5, (12, 13.5))], "datum.flat", ghost=True),
                             arrow(*P(6, 6, 5.5, (12, 13.5)), P(6, 6, 5.5, (12, 13.5))[0], 1.2, "axis.z", 2.2)])
    I["cam_sanity"] = ("Sprawdzenie bezpieczeństwa", "cam",
                       [path("M12 2.5 L19.5 5.5 V11.5 C19.5 16.5 16 19.6 12 21.5 C8 19.6 4.5 16.5 4.5 11.5 V5.5 Z", "body.top"),
                        pline([(8.3, 12), (11, 14.8), (15.8, 9.2)], "ok.line")])
    code = [line(8, 11.2, 10.4, 11.2, "path.thick"), line(11.6, 11.2, 15.8, 11.2, "edge.thin"),
            line(8, 14.2, 10.4, 14.2, "path.thick"), line(11.6, 14.2, 14.6, 14.2, "edge.thin"),
            line(8, 17.2, 10.4, 17.2, "path.thick"), line(11.6, 17.2, 16, 17.2, "edge.thin")]
    I["cam_post"] = ("Generuj program (G-code)", "cam", doc() + code)
    I["cam_post_selected"] = ("Postprocesor zaznaczonych", "cam", doc() + code + badge_plus())

    # ---- narzędzia / podgląd ---------------------------------------------------
    sim = (stock((12, 12), w=11, d=11, h=3)
           + [ipath([(1.5, 9, 3), (1.5, 2.5, 3), (5, 2.5, 3), (5, 9, 3), (8.5, 9, 3), (8.5, 3, 3)], (12, 12), "path")]
           + endmill(8.5, 3, 3, (12, 12), r=1.8, h=4.0, shank=3.2))
    I["cam_simulate"] = ("Symulator CAM", "cam", sim + play_badge())
    I["cam_simulate_legacy"] = ("Starszy symulator", "cam", sim + play_badge("badge.gray"))
    I["cam_inspect"] = ("Sprawdź ścieżkę", "cam",
                        stock((11, 13), h=T) + [ipath([(2, 9, T), (2, 3, T), (6, 3, T), (6, 9, T), (10, 9, T), (10, 3, T)],
                                                      (11, 13), "path")]
                        + [circle(17.2, 7, 4.4, "lens"), line(20.3, 10.1, 22.6, 12.4, "arrow.bold")])
    I["cam_select_loop"] = ("Zaznacz pętlę", "cam",
                            stock(o, h=T) + [ipath(rrect(2, 2, 10, 10, T, 2.2), o, "edge", closed=True)])
    I["cam_op_toggle"] = ("Włącz / wyłącz operację", "cam",
                          [path("M3.5 8 H20.5 A4 4 0 0 1 20.5 16 H3.5 A4 4 0 0 1 3.5 8 Z", "body.top"),
                           circle(16.5, 12, 3.1, "add.top"), line(5.5, 12, 10.5, 12, "path.thick")])
    I["cam_toolbit"] = ("Narzędzie skrawające", "cam", endmill(0, 0, 0, (10.5, 15.5), r=2.4, h=6.5, shank=4.5) + badge_plus())

    # ---- operacje: płyta 11x11x3 nisko, duże narzędzie z tyłu, cienka ścieżka --------------
    T = 3
    o = (12, 12)
    plate = lambda: stock(o, w=11, d=11, h=T)  # noqa: E731
    I["cam_profile"] = ("Profil", "cam",
                        stock(o, w=11, d=11, h=1.6) + box(3, 3, 1.6, 5, 5, 3, "body", o)
                        + [ipath(rrect(1, 1, 9, 9, 1.6, 2.0), o, "path", closed=True)]
                        + endmill(9, 3.5, 1.6, o, r=1.9, h=4.2, shank=3.2))
    I["cam_pocket"] = ("Obróbka kieszeni", "cam",
                       plate() + pocket_cut(1.8, 1.8, 9.2, 9.2, T, 0.8, o)
                       + [ipath(rrect(3.2, 3.2, 7.8, 7.8, 0.8, 1.0), o, "path", closed=True)]
                       + endmill(5.5, 3.6, 0.8, o, r=1.9, h=4.4, shank=3.4))
    I["cam_facing"] = ("Frezowanie czołowe", "cam",
                       plate()
                       + [ipath([(1, 8.5, T), (10, 8.5, T), (10, 5.5, T), (1, 5.5, T), (1, 2.5, T), (6, 2.5, T)], o, "path")]
                       + cyl(3.4, 1.6, "tool", o, 6, 2.5, T) + cyl(1.5, 4.2, "tool", o, 6, 2.5, T + 1.6))
    I["cam_helix"] = ("Helisa", "cam",
                      plate() + pocket_cut(3.2, 3.2, 7.8, 7.8, T, 0.4, o)
                      + [ipath([(5.5 + 2.1 * math.cos(t), 5.5 + 2.1 * math.sin(t), T + 1.2 - t * 0.27)
                                for t in [i * 0.3 for i in range(48)]], o, "path")]
                      + endmill(5.5, 5.5, T + 3.0, o, r=1.3, h=3.0, shank=2.6))
    I["cam_adaptive"] = ("Adaptacyjnie", "cam",
                         plate() + pocket_cut(1.8, 1.8, 9.2, 9.2, T, 0.8, o)
                         + [ipath([(3.0 + 0.55 * t + 1.5 * math.cos(1.25 * t), 6.4 + 2.0 * math.sin(1.25 * t), 0.8)
                                   for t in [i * 0.2 for i in range(46)]], o, "path")]
                         + endmill(8.2, 3.2, 0.8, o, r=1.6, h=4.4, shank=3.4))
    I["cam_slot"] = ("Rowek", "cam",
                     plate() + pocket_cut(1.2, 4.3, 9.8, 6.7, T, 0.9, o)
                     + [ipath([(2.4, 5.5, 0.9), (8.6, 5.5, 0.9)], o, "path")]
                     + endmill(8.6, 5.5, 0.9, o, r=1.15, h=4.6, shank=3.6))
    I["cam_drill"] = ("Wiercenie", "cam",
                      plate() + pocket_cut(4.4, 4.4, 6.6, 6.6, T, 0.3, o) + drill(5.5, 5.5, T + 1.2, o, r=1.25, h=4.8, shank=2.4))
    I["cam_thread"] = ("Frezowanie gwintów", "cam",
                       plate() + pocket_cut(2.8, 2.8, 8.2, 8.2, T, 0.3, o)
                       + [ipath([(5.5 + 2.3 * math.cos(t), 5.5 + 2.3 * math.sin(t), T - 0.3 - t * 0.2)
                                 for t in [i * 0.3 for i in range(42)]], o, "cut.line")]
                       + endmill(6.3, 4.4, 0.9, o, r=0.8, h=2.2, shank=5.2))
    I["cam_engrave"] = ("Grawerowanie", "cam",
                        plate() + [ipath([(1.8, 8.8, T), (4.2, 2.8, T), (6.6, 8.8, T)], o, "path"),
                                   ipath([(2.8, 6.4, T), (5.6, 6.4, T)], o, "path")]
                        + vbit(8.6, 3.4, T, o, r=2.0, h=3.4, shank=3.0))
    I["cam_deburr"] = ("Gratowanie", "cam",
                       plate() + [line(*P(11, 0, T, o), *P(11, 11, T, o), "path.thick"),
                                  line(*P(0, 11, T, o), *P(11, 11, T, o), "path.thick")]
                       + vbit(11, 4, T, o, r=2.0, h=3.4, shank=3.0))
    I["cam_vcarve"] = ("Wycięcie V", "cam",
                       plate()
                       + [poly([P(1, 4, T, o), P(10, 4, T, o), P(10, 5.5, 0.9, o), P(1, 5.5, 0.9, o)], "cut.left"),
                          poly([P(1, 5.5, 0.9, o), P(10, 5.5, 0.9, o), P(10, 7, T, o), P(1, 7, T, o)], "cut.top")]
                       + vbit(7.8, 5.5, 0.9, o, r=2.0, h=3.6, shank=3.0))
    I["cam_pocket3d"] = ("Kieszeń 3D", "cam",
                         plate()
                         + [path("M%s %s Q%s %s %s %s Q%s %s %s %s Z" % (*P(1.5, 1.5, T, o), *P(5.5, 5.5, -3.0, o),
                                                                       *P(9.5, 1.5, T, o), *P(9.5, 9.5, T, o),
                                                                       *P(1.5, 9.5, T, o)), "cut.top"),
                            path("M%s %s Q%s %s %s %s" % (*P(1.5, 5.5, T, o), *P(5.5, 5.5, -2.0, o), *P(9.5, 5.5, T, o)),
                                 "path")]
                         + endmill(7.2, 3.6, 1.6, o, r=1.5, h=4.0, shank=3.4))

    # ---- modyfikacje ścieżek ---------------------------------------------------
    oc = (11, 9.5)
    I["cam_op_copy"] = ("Kopiuj operację", "cam",
                        stock(oc, w=10, d=10, h=2.5) + pocket_cut(2, 2, 8, 8, 2.5, 1.0, oc)
                        + [ipath(rrect(3, 3, 7, 7, 1.0, 1.0), oc, "path", closed=True)] + badge_plus())
    oa = (12, 12)
    I["cam_array"] = ("Szyk operacji", "cam",
                      stock(oa, w=14, d=6, h=3)
                      + pocket_cut(1, 1.5, 4, 4.5, 3, 1.2, oa) + pocket_cut(5.5, 1.5, 8.5, 4.5, 3, 1.2, oa)
                      + pocket_cut(10, 1.5, 13, 4.5, 3, 1.2, oa))
    I["cam_simple_copy"] = ("Prosta kopia", "cam",
                            stock((9.5, 8), w=7, d=7, h=2.5, kind="stock") + stock((14.5, 12.5), w=7, d=7, h=2.5))
    I["cam_dressup"] = ("Modyfikacja ścieżki", "cam",
                        stock(o, h=T)
                        + [ipath([(1.5, 9, T), (1.5, 3, T), (7, 3, T)], o, "path.back"),
                           ipath([(1.5, 9, T), (1.5, 5, T)] + [(1.5 + 2 * (1 - math.cos(a)), 5 - 2 * math.sin(a), T)
                                                              for a in [i * math.pi / 12 for i in range(7)]] + [(7, 3, T)],
                                 o, "path"),
                           circle(*P(1.5, 3, T, o), 1.5, "accent.dot")])
    return I
