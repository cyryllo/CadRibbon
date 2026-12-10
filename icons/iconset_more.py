# -*- coding: utf-8 -*-
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
"""Pozostałe ikony zestawu v2 (styl „Bryła 3D”): wstążka, szkic, powierzchnie, narzędzia, CAM, złożenia.
Kształty i role jak w iconkit.py."""

import math

from iconkit import P, arrow, badge_plus, box, circle, ellipse, iso_ellipse, line, path, pline, poly


def cyl(r, h, kind, o, x=0.0, y=0.0, z=0.0):
    """Walec pionowy w rzucie izometrycznym (cieniowane boki + górna podstawa)."""
    cb, ct = P(x, y, z, o), P(x, y, z + h, o)
    rx, ry = round(1.2247 * r, 2), round(0.7071 * r, 2)
    left = path("M%s %s A%s %s 0 0 0 %s %s L%s %s L%s %s Z" % (cb[0] - rx, cb[1], rx, ry, cb[0], cb[1] + ry,
                                                              ct[0], ct[1] + ry, ct[0] - rx, ct[1]), kind + ".left",
                nostroke=True)
    right = path("M%s %s A%s %s 0 0 0 %s %s L%s %s L%s %s Z" % (cb[0], cb[1] + ry, rx, ry, cb[0] + rx, cb[1],
                                                               ct[0] + rx, ct[1], ct[0], ct[1] + ry), kind + ".right",
                 nostroke=True)
    outline = path("M%s %s A%s %s 0 0 0 %s %s V%s M%s %s V%s" % (cb[0] - rx, cb[1], rx, ry, cb[0] + rx, cb[1], ct[1],
                                                                 cb[0] - rx, cb[1], ct[1]), "outline")
    return [left, right, outline, ellipse(ct[0], ct[1], rx, ry, kind + ".top")]


def ok_badge():
    return [circle(18.2, 18.2, 4.6, "ok"), pline([(16.1, 18.3), (17.7, 19.9), (20.4, 16.7)], "glyph")]


def doc(role="file"):
    return [path("M5.5 2.5 H14 L18.5 7 V21.5 H5.5 Z", role), path("M14 2.5 V7 H18.5", "edge.thin")]


def arc_arrow(cx, cy, r, a0, a1, role="accent", head=2.2):
    """Łuk ze strzałką na końcu (kąty w stopniach, rośnie zgodnie z ruchem wskazówek zegara na ekranie)."""
    p0 = (round(cx + r * math.cos(math.radians(a0)), 2), round(cy + r * math.sin(math.radians(a0)), 2))
    p1 = (round(cx + r * math.cos(math.radians(a1)), 2), round(cy + r * math.sin(math.radians(a1)), 2))
    large = 1 if abs(a1 - a0) > 180 else 0
    sweep = 1 if a1 > a0 else 0
    t = (-math.sin(math.radians(a1)), math.cos(math.radians(a1)))
    if a1 < a0:
        t = (-t[0], -t[1])
    n = (-t[1], t[0])
    a = (round(p1[0] - t[0] * head + n[0] * head * 0.85, 2), round(p1[1] - t[1] * head + n[1] * head * 0.85, 2))
    b = (round(p1[0] - t[0] * head - n[0] * head * 0.85, 2), round(p1[1] - t[1] * head - n[1] * head * 0.85, 2))
    return [path("M%s %s A%s %s 0 %d %d %s %s" % (p0[0], p0[1], r, r, large, sweep, p1[0], p1[1]), role),
            pline([a, p1, b], role)]


def pts(*xy):
    return [(xy[i], xy[i + 1]) for i in range(0, len(xy), 2)]


def more(I):
    # ===================== BRYŁA: UTWÓRZ ==========================================
    I["body_new"] = ("Nowa bryła", "create", box(0, 0, 0, 8, 8, 6.5, "add", (11, 10.5)) + badge_plus())
    I["body"] = ("Bryła", "create", box(0, 0, 0, 8, 8, 6.5, "add", (12, 12)))
    I["box"] = ("Prostopadłościan", "create", box(0, 0, 0, 9, 7, 6, "add", (12.9, 11.5)))
    I["cylinder"] = ("Walec", "create", cyl(5, 9, "add", (12, 15.5)))
    o = (12, 16)
    I["groove"] = ("Rowek obrotowy", "create",
                   cyl(5, 10, "body", o)
                   + [path("M%s %s A6.12 3.54 0 0 0 %s %s" % (12 - 6.12, 16 - 5, 12 + 6.12, 16 - 5), "cut.band")])
    I["sweep"] = ("Przeciągnięcie", "create",
                  [path("M3.5 19.5 C 3.5 11, 12 15.5, 13 9 S 17.5 3.5, 21 3.5", "tube.outer"),
                   path("M3.5 19.5 C 3.5 11, 12 15.5, 13 9 S 17.5 3.5, 21 3.5", "tube.inner"),
                   ellipse(3.5, 19.6, 3.1, 1.6, "sketch", fill=True)])
    I["helix"] = ("Spirala", "create",
                  [line(12, 1.5, 12, 22.5, "axis")]
                  + [path("M5 %s A7 2.4 0 0 1 19 %s" % (y, y - 3.2), "coil.back") for y in (20, 15.5, 11, 6.5)]
                  + [path("M19 %s A7 2.4 0 0 1 5 %s" % (y, y + 1.3), "coil.front") for y in (16.8, 12.3, 7.8, 3.3)])
    I["mirror"] = ("Lustro", "create",
                   [poly(pts(12, 2, 12, 22, 12, 22, 12, 2), "datum.flat")]
                   + box(0, 0, 0, 5, 5, 6, "body", (6.5, 13))
                   + box(0, 0, 0, 5, 5, 6, "add", (17.5, 13))
                   + [line(12, 1.5, 12, 22.5, "axis")])
    I["pattern_linear"] = ("Szyk liniowy", "create",
                           box(0, 0, 0, 4, 4, 4, "body", (5, 9)) + box(0, 0, 0, 4, 4, 4, "add", (11, 12.5))
                           + box(0, 0, 0, 4, 4, 4, "add", (17, 16)) + [arrow(3, 20.5, 19.5, 11, "accent", 2.2)])
    polar = []
    for i in range(6):
        a = math.radians(-90 + i * 60)
        x, y = 12 + 7.6 * math.cos(a), 12.5 + 5.4 * math.sin(a)
        polar += cyl(1.7, 2.6, "body" if i == 0 else "add", (round(x, 2), round(y + 1.3, 2)))
    I["pattern_polar"] = ("Szyk kołowy", "create",
                          [ellipse(12, 12.5, 7.6, 5.4, "axis")] + polar + [circle(12, 12.5, 1.2, "datum.dot")])

    # ===================== BRYŁA: MODYFIKUJ =======================================
    o = (12, 10.5)
    r = 3.0
    I["fillet"] = ("Zaokrąglenie", "modify",
                   box(0, 0, 0, 10, 10, 7, "body", o, faces=("left",))
                   + [poly([P(10, 0, 0, o), P(10, 10, 0, o), P(10, 10, 7 - r, o), P(10, 0, 7 - r, o)], "body.right"),
                      poly([P(0, 0, 7, o), P(10 - r, 0, 7, o), P(10 - r, 10, 7, o), P(0, 10, 7, o)], "body.top"),
                      path("M%s %s Q%s %s %s %s L%s %s Q%s %s %s %s Z" % (
                          *P(10 - r, 0, 7, o), *P(10, 0, 7, o), *P(10, 0, 7 - r, o), *P(10, 10, 7 - r, o),
                          *P(10, 10, 7, o), *P(10 - r, 10, 7, o)), "add.top")])
    I["chamfer"] = ("Fazowanie", "modify",
                    box(0, 0, 0, 10, 10, 7, "body", o, faces=("left",))
                    + [poly([P(10, 0, 0, o), P(10, 10, 0, o), P(10, 10, 7 - r, o), P(10, 0, 7 - r, o)], "body.right"),
                       poly([P(0, 0, 7, o), P(10 - r, 0, 7, o), P(10 - r, 10, 7, o), P(0, 10, 7, o)], "body.top"),
                       poly([P(10 - r, 0, 7, o), P(10, 0, 7 - r, o), P(10, 10, 7 - r, o), P(10 - r, 10, 7, o)],
                            "add.right")])
    o = (12, 11)
    t = 2.2
    I["draft"] = ("Pochylenie", "modify",
                  [poly([P(0, 10, 0, o), P(10, 10, 0, o), P(10 - t, 10 - t, 8, o), P(t, 10 - t, 8, o)], "body.left"),
                   poly([P(10, 0, 0, o), P(10, 10, 0, o), P(10 - t, 10 - t, 8, o), P(10 - t, t, 8, o)], "add.right"),
                   poly([P(t, t, 8, o), P(10 - t, t, 8, o), P(10 - t, 10 - t, 8, o), P(t, 10 - t, 8, o)], "body.top"),
                   line(*P(10, 0, 0, o), *P(10, 0, 8, o), "axis")])
    I["boolean"] = ("Operacja logiczna", "modify",
                    box(0, 0, 0, 7, 7, 6, "body", (8.5, 8)) + box(0, 0, 0, 7, 7, 6, "add", (15.5, 12.5)))
    I["transform"] = ("Przesuń / obróć", "modify",
                      [arrow(12, 12, 12, 2.2, "arrow", 2.4), arrow(12, 12, 12, 21.8, "arrow", 2.4),
                       arrow(12, 12, 2.2, 12, "arrow", 2.4), arrow(12, 12, 21.8, 12, "arrow", 2.4)]
                      + box(0, 0, 0, 4, 4, 4, "add", (12, 12)))

    # ===================== KONSTRUKCJA ===========================================
    o = (12, 14)
    I["datum_line"] = ("Oś pomocnicza", "construct",
                       [poly([P(0, 0, 0, o), P(11, 0, 0, o), P(11, 11, 0, o), P(0, 11, 0, o)], "sheet"),
                        line(5, 20, 19, 4, "datum.line"), circle(5, 20, 1.7, "datum.end"), circle(19, 4, 1.7, "datum.end")])
    I["datum_point"] = ("Punkt pomocniczy", "construct",
                        [line(12, 3, 12, 8.5, "datum.line"), line(12, 15.5, 12, 21, "datum.line"),
                         line(3, 12, 8.5, 12, "datum.line"), line(15.5, 12, 21, 12, "datum.line"),
                         circle(12, 12, 3.2, "datum.end")])
    o = (8.5, 15.5)
    I["local_cs"] = ("Lokalny układ współrz.", "construct",
                     [arrow(*o, *P(10, 0, 0, o), "axis.x", 2.2), arrow(*o, *P(0, 10, 0, o), "axis.y", 2.2),
                      arrow(*o, o[0], o[1] - 12, "axis.z", 2.2), circle(*o, 1.7, "point")])
    I["binder"] = ("Łącznik geometrii", "construct",
                   [path("M9.5 8 H6.5 A4 4 0 0 0 6.5 16 H9.5", "link"), path("M14.5 8 H17.5 A4 4 0 0 1 17.5 16 H14.5", "link"),
                    line(8, 12, 16, 12, "link")])

    # ===================== ZŁÓŻ =================================================
    I["assembly"] = ("Złożenie", "assembly", box(0, 0, 0, 6, 6, 4, "add", (12, 6.5)) + box(0, 0, 0, 9, 9, 4, "body", (12, 12)))
    I["assembly_new"] = ("Nowe złożenie", "assembly",
                         box(0, 0, 0, 6, 6, 4, "add", (11, 6.5)) + box(0, 0, 0, 9, 9, 4, "body", (11, 12)) + badge_plus())
    I["solve"] = ("Rozwiąż złożenie", "assembly",
                  box(0, 0, 0, 6, 6, 4, "add", (10.5, 6.5)) + box(0, 0, 0, 9, 9, 4, "body", (10.5, 12)) + ok_badge())

    # ===================== ZBADAJ / WSTAW ========================================
    o = (12, 11)
    I["section"] = ("Przekrój", "inspect",
                    box(0, 0, 0, 10, 10, 7, "body", o, faces=("left", "top"))
                    + [poly([P(10, 0, 0, o), P(10, 5, 0, o), P(10, 5, 7, o), P(10, 0, 7, o)], "body.right"),
                       poly([P(0, 5, 0, o), P(10, 5, 0, o), P(10, 5, 7, o), P(0, 5, 7, o)], "cut.left"),
                       poly([P(-2, 5, -1.5, o), P(12, 5, -1.5, o), P(12, 5, 9, o), P(-2, 5, 9, o)], "datum.flat",
                            ghost=True)])
    I["check"] = ("Sprawdź geometrię", "inspect", box(0, 0, 0, 8, 8, 6.5, "body", (11, 10.5)) + ok_badge())
    I["import"] = ("Importuj plik", "file",
                   [path("M3.5 13.5 V20.5 H20.5 V13.5", "tray")] + box(0, 0, 0, 5, 5, 3.5, "body", (12, 15.5))
                   + [arrow(12, 1.5, 12, 9.5, "accent", 2.6)])
    I["image"] = ("Obraz referencyjny", "file",
                  [path("M3 5 H21 V19 H3 Z", "body.flat"), path("M3.6 18.4 L9 11.5 L13 15.5 L16 12.5 L20.4 18.4 Z", "add.left"),
                   circle(16.3, 8.6, 1.8, "sun")])
    I["clone"] = ("Klon bryły", "file", box(0, 0, 0, 7, 7, 5.5, "stock", (9, 7.5)) + box(0, 0, 0, 7, 7, 5.5, "add", (14, 12.5)))

    # ===================== SZKIC ================================================
    def dots(*xy, role="point", r=1.5):
        return [circle(xy[i], xy[i + 1], r, role) for i in range(0, len(xy), 2)]

    I["sk_polyline"] = ("Polilinia", "sketch", [pline(pts(4, 18, 9, 7.5, 15, 15.5, 20, 6), "sketch")] + dots(4, 18, 9, 7.5, 15, 15.5, 20, 6))
    I["sk_arc"] = ("Łuk", "sketch", [path("M4.5 17 A7.5 7.5 0 0 1 19.5 17", "sketch")] + dots(4.5, 17, 19.5, 17)
                   + [circle(12, 17, 1.2, "con.thin")])
    I["sk_slot"] = ("Fasolka (Slot)", "sketch", [path("M8 7.5 H16 A4.5 4.5 0 0 1 16 16.5 H8 A4.5 4.5 0 0 1 8 7.5 Z", "sketch")]
                    + dots(8, 12, 16, 12, r=1.2))
    hexa = [(round(12 + 8.5 * math.cos(math.radians(-90 + 60 * i)), 2), round(12 + 8.5 * math.sin(math.radians(-90 + 60 * i)), 2))
            for i in range(6)]
    I["sk_polygon"] = ("Wielokąt foremny", "sketch", [poly(hexa, "sketch"), circle(12, 12, 1.2, "point"),
                                                       line(12, 12, *hexa[1], "con.thin")])
    I["sk_spline"] = ("Krzywa B-spline", "sketch",
                      [pline(pts(4, 18.5, 8, 4.5, 16, 19.5, 20, 5.5), "con.dash"), path("M4 18.5 C8 4.5, 16 19.5, 20 5.5", "sketch")]
                      + dots(4, 18.5, 20, 5.5) + [circle(8, 4.5, 1.4, "point.open"), circle(16, 19.5, 1.4, "point.open")])
    I["sk_point"] = ("Punkt", "sketch", [circle(12, 12, 5.2, "con.dash"), circle(12, 12, 2.4, "sketch.dot")])
    I["sk_external"] = ("Rzutuj geometrię", "sketch",
                        box(0, 0, 0, 7, 7, 4, "body", (12, 7.5))
                        + [line(*P(7, 0, 0, (12, 7.5)), P(7, 0, 0, (12, 7.5))[0], 17.5, "con.dash"),
                           line(*P(0, 7, 0, (12, 7.5)), P(0, 7, 0, (12, 7.5))[0], 17.5, "con.dash"),
                           pline([(P(0, 7, 0, (12, 7.5))[0], 17.5), (12, 21), (P(7, 0, 0, (12, 7.5))[0], 17.5)], "projected")])
    I["sk_fillet"] = ("Zaokrąglenie szkicu", "sketch",
                      [line(4, 20.5, 4, 11, "sketch.thin"), line(11, 4, 20.5, 4, "sketch.thin"), path("M4 11 A7 7 0 0 1 11 4", "sketch")]
                      + dots(4, 11, 11, 4))
    I["sk_trim"] = ("Przytnij", "sketch",
                    [line(3.5, 12, 12, 12, "sketch"), line(12, 12, 20.5, 12, "cut.dash"), line(12, 3.5, 12, 20.5, "sketch")]
                    + dots(12, 12) + [path("M16 6.5 L20 2.5 M16 2.5 L20 6.5", "cut.line")])
    I["sk_extend"] = ("Wydłuż", "sketch",
                      [line(3, 19, 11.5, 10.5, "sketch"), line(11.5, 10.5, 18, 4, "sketch.dash"), line(18, 1.5, 18, 13, "sketch.thin")]
                      + dots(3, 19) + [arrow(12.5, 9.5, 16.8, 5.2, "accent", 2.0)])
    I["sk_offset"] = ("Odsunięcie", "sketch", [path("M4 19.5 C 8 9.5, 16 9.5, 20 19.5", "sketch"),
                                               path("M3 13.5 C 7 3, 17 3, 21 13.5", "sketch.dash"),
                                               arrow(12, 12, 12, 6.8, "accent", 2.0)])
    I["sk_mirror"] = ("Odbicie lustrzane", "sketch", [line(12, 2, 12, 22, "axis"), pline(pts(4, 17.5, 6, 7.5, 10, 12), "sketch"),
                                                     pline(pts(20, 17.5, 18, 7.5, 14, 12), "sketch.dash")])
    I["sk_construction"] = ("Linia konstrukcyjna", "sketch", [line(4.5, 19.5, 19.5, 4.5, "construction")]
                            + dots(4.5, 19.5, 19.5, 4.5, role="point.open"))
    I["sk_leave"] = ("Zakończ szkic", "sketch",
                     [poly([P(0, 0, 0, (11.5, 12)), P(11, 0, 0, (11.5, 12)), P(11, 11, 0, (11.5, 12)), P(0, 11, 0, (11.5, 12))], "sheet"),
                      poly([P(2.5, 3, 0, (11.5, 12)), P(8.5, 3, 0, (11.5, 12)), P(8.5, 8, 0, (11.5, 12)), P(2.5, 8, 0, (11.5, 12))], "sketch")]
                     + ok_badge())

    # ===================== WIĄZANIA ==============================================
    I["c_horizontal"] = ("Poziomo", "constraint", [line(3.5, 15, 20.5, 15, "sketch")] + dots(3.5, 15, 20.5, 15)
                         + [line(8.5, 8.5, 15.5, 8.5, "con.mark.line")])
    I["c_vertical"] = ("Pionowo", "constraint", [line(9, 3.5, 9, 20.5, "sketch")] + dots(9, 3.5, 9, 20.5)
                       + [line(15.5, 8.5, 15.5, 15.5, "con.mark.line")])
    I["c_parallel"] = ("Równolegle", "constraint", [line(3, 15, 13, 5, "sketch"), line(11, 19, 21, 9, "sketch"),
                                                     line(14.2, 14.3, 16.4, 12.1, "con.mark.line"), line(16.3, 16.4, 18.5, 14.2, "con.mark.line")])
    I["c_perpendicular"] = ("Prostopadle", "constraint", [pline(pts(5, 4, 5, 19, 20, 19), "sketch"),
                                                           path("M5 13.5 H10.5 V19", "con.mark.line")])
    I["c_tangent"] = ("Styczność", "constraint", [circle(10, 14, 6.2, "sketch"), line(2.5, 7.8, 21.5, 7.8, "sketch"),
                                                  circle(10, 7.8, 2.2, "con.mark")])
    I["c_equal"] = ("Równość", "constraint", [line(3, 6.5, 12.5, 6.5, "sketch"), line(11.5, 17.5, 21, 17.5, "sketch"),
                                              line(14.5, 10.5, 20.5, 10.5, "con.mark.line"), line(14.5, 13.5, 20.5, 13.5, "con.mark.line")])
    I["c_symmetric"] = ("Symetria", "constraint", [line(3.5, 20.5, 20.5, 3.5, "axis")] + dots(7, 9, 15, 17, role="sketch.dot", r=2.1)
                        + [arrow(10.2, 12.2, 8.3, 10.3, "con", 1.8), arrow(11.8, 13.8, 13.7, 15.7, "con", 1.8)])
    I["c_lock"] = ("Zablokuj", "constraint", [path("M6 11 H18 V20.5 H6 Z", "lock"), path("M8.5 11 V8 A3.5 3.5 0 0 1 15.5 8 V11", "con"),
                                             circle(12, 15.5, 1.4, "lock.hole")])

    # ===================== POWIERZCHNIA ==========================================
    patch_d = "M3 15 Q 8 6 13 6 Q 19 7 21 10 Q 17 15 13 20 Q 7 19 3 15 Z"
    I["surf_fill"] = ("Wypełnienie", "create", [path(patch_d, "add.top"), path("M8 9.5 Q 12 12 17 9.5", "edge.thin"),
                                                 path("M10 7 Q 11 13 9 18.5", "edge.thin")])
    I["surf_boundary"] = ("Powierzchnia z krawędzi", "create", [path(patch_d, "add.top"), path(patch_d, "datum.edge.thick")]
                          + [circle(x, y, 1.6, "point") for x, y in ((3, 15), (13, 6), (21, 10), (13, 20))])
    I["surf_sections"] = ("Powierzchnia z przekrojów", "create",
                          [path("M3 18 Q 8 14 13 17 T 21 16 L 21 6 Q 16 3 13 7 T 3 8 Z", "add.top")]
                          + [path("M3 %s Q 8 %s 13 %s T 21 %s" % (y, y - 4, y - 1, y - 2), "sketch") for y in (8, 13, 18)])
    I["surf_blend"] = ("Krzywa przejściowa", "create", [path("M2 19.5 Q 6 17.5 8 13", "sketch.thin"), path("M22 4.5 Q 18 6.5 16 11", "sketch.thin"),
                                                        path("M8 13 C 10 8, 14 16, 16 11", "sketch")]
                       + [circle(8, 13, 1.6, "datum.end"), circle(16, 11, 1.6, "datum.end")])
    I["surf_extend"] = ("Wydłuż ścianę", "modify", [path("M3 16 Q 6 8 12 7 L 13 17 Q 8 18 3 16 Z", "add.top"),
                                                     path("M12 7 L 19.5 6 L 20.5 16 L 13 17", "sketch.dash"),
                                                     arrow(13.5, 12, 20, 11.2, "accent", 2.0)])
    I["surf_offset"] = ("Odsunięcie powierzchni", "modify",
                        [path("M3 10 Q 8 3 13 3 Q 19 4 21 6 Q 17 10 13 14 Q 7 13 3 10 Z", "body.top"),
                         path("M3 17 Q 8 10 13 10 Q 19 11 21 13 Q 17 17 13 21 Q 7 20 3 17 Z", "add.top")])

    # ===================== NARZĘDZIA / PLIK =====================================
    I["macro_run"] = ("Uruchom makro", "file", doc() + [poly(pts(9.5, 11, 9.5, 18.5, 15.8, 14.75), "accent.fill")])
    I["macro_record"] = ("Nagraj makro", "file", doc() + [circle(12, 14.5, 3.7, "rec")])
    I["spreadsheet"] = ("Arkusz parametrów", "file",
                        [path("M3 4 H21 V20 H3 Z", "body.top"), path("M3 4 H21 V8 H3 Z", "add.left")]
                        + [line(9, 4, 9, 20, "edge.thin"), line(15, 4, 15, 20, "edge.thin"), line(3, 12, 21, 12, "edge.thin"),
                           line(3, 16, 21, 16, "edge.thin")])
    I["addons"] = ("Menedżer dodatków", "file",
                   box(0, 0, 0, 4.5, 4.5, 3.5, "body", (7, 7)) + box(0, 0, 0, 4.5, 4.5, 3.5, "body", (17, 7))
                   + box(0, 0, 0, 4.5, 4.5, 3.5, "body", (7, 15)) + box(0, 0, 0, 4.5, 4.5, 3.5, "add", (17, 15)))
    gear = []
    for i in range(16):
        a0, a1 = math.radians(i * 22.5 - 6), math.radians(i * 22.5 + 6)
        rr = 9 if i % 2 == 0 else 6.9
        gear += [(round(12 + rr * math.cos(a0), 2), round(12 + rr * math.sin(a0), 2)),
                 (round(12 + rr * math.cos(a1), 2), round(12 + rr * math.sin(a1), 2))]
    I["prefs"] = ("Preferencje", "file", [poly(gear, "body.left"), circle(12, 12, 3.2, "add.top")])
    I["customize"] = ("Dostosuj", "file", [line(4, 6, 20, 6, "edge.thick"), line(4, 12, 20, 12, "edge.thick"), line(4, 18, 20, 18, "edge.thick"),
                                           circle(9, 6, 2.3, "add.top"), circle(15, 12, 2.3, "add.top"), circle(7, 18, 2.3, "add.top")])
    I["file_new"] = ("Nowy", "file", doc() + [line(9, 14, 15, 14, "accent"), line(12, 11, 12, 17, "accent")])
    I["file_open"] = ("Otwórz", "file", [path("M2.5 6 H9 L11 8 H19.5 V18.5 H2.5 Z", "body.left"),
                                         path("M2.5 18.5 L6 11 H22 L18.5 18.5 Z", "add.top")])
    I["save"] = ("Zapisz", "file", [path("M4 4 H17 L20 7 V20 H4 Z", "add.left"), path("M8 4 H16 V9 H8 Z", "body.top"),
                                    path("M7 13 H17 V20 H7 Z", "body.top")])
    I["undo"] = ("Cofnij", "file", [path("M9 6 L4 11 L9 16", "arrow.bold"), path("M4 11 H14 A5 5 0 0 1 14 21 H11", "arrow.bold")])
    I["redo"] = ("Ponów", "file", [path("M15 6 L20 11 L15 16", "arrow.bold"), path("M20 11 H10 A5 5 0 0 0 10 21 H13", "arrow.bold")])
    I["home"] = ("Start", "file", [path("M6 10.5 V20 H18 V10.5", "body.left"), path("M3.5 11.5 L12 4 L20.5 11.5", "arrow.bold"),
                                   path("M10 20 V14.5 H14 V20 Z", "add.top")])
    I["search"] = ("Szukaj", "file", [circle(10.5, 10.5, 6.2, "lens"), line(15.2, 15.2, 20.6, 20.6, "arrow.bold")])
    I["help"] = ("Pomoc", "file", [circle(12, 12, 9, "lens"), path("M9.3 9.6 A2.8 2.8 0 1 1 12.6 12.4 Q12 12.8 12 13.8 V14.3", "accent"),
                                   circle(12, 17.3, 1.3, "accent.fill")])

    # ===================== CAM ==================================================
    I["cam_workplane"] = ("Płaszczyzna robocza", "cam",
                          [poly([P(0, 0, 0, (12, 13)), P(11, 0, 0, (12, 13)), P(11, 11, 0, (12, 13)), P(0, 11, 0, (12, 13))], "datum.flat"),
                           arrow(12, 18.5, 12, 3, "axis.z", 2.4)])
    I["cam_sanity"] = ("Sprawdzenie bezpieczeństwa", "cam",
                       [path("M12 2.5 L19.5 5.5 V11.5 C19.5 16.5 16 19.6 12 21.5 C8 19.6 4.5 16.5 4.5 11.5 V5.5 Z", "body.top"),
                        pline(pts(8.3, 12, 11, 14.8, 15.8, 9.2), "ok.line")])
    I["cam_post_selected"] = ("Postprocesor zaznaczonych", "cam", doc() + [line(8, 11, 15, 11, "path"), line(8, 14, 13, 14, "path"),
                                                                          line(8, 17, 15.5, 17, "path")] + badge_plus())
    I["cam_simulate_legacy"] = ("Starszy symulator", "cam", [path("M2.5 18.5 C5 10, 9 16, 11 9 S 16 3, 20.5 5", "path"),
                                                              circle(11, 9, 2.4, "tool.flat")])
    I["cam_inspect"] = ("Sprawdź ścieżkę", "cam", [path("M2.5 20 C5 12, 8 17, 10 10.5 S 14 4, 17 4.5", "path"),
                                                  circle(14, 14, 5, "lens"), line(17.6, 17.6, 21.5, 21.5, "arrow.bold")])
    I["cam_select_loop"] = ("Zaznacz pętlę", "cam", [path("M8 6 H16 A4 4 0 0 1 20 10 V14 A4 4 0 0 1 16 18 H8 A4 4 0 0 1 4 14 V10 A4 4 0 0 1 8 6 Z", "body.flat"),
                                                    path("M8 6 H16 A4 4 0 0 1 20 10 V14 A4 4 0 0 1 16 18 H8 A4 4 0 0 1 4 14 V10 A4 4 0 0 1 8 6 Z", "edge")])
    I["cam_op_toggle"] = ("Włącz / wyłącz operację", "cam", [path("M2.5 18 C5 11, 9 15, 11 9 S 16 4, 21 5", "path"),
                                                             path("M4 4 L20 20", "cut.line")])
    I["cam_toolbit"] = ("Narzędzie skrawające", "cam",
                        [path("M9.2 2.5 H14.8 V7 H9.2 Z", "tool.flat"), path("M9.6 7 H14.4 V16 L12 20.5 L9.6 16 Z", "tool.top"),
                         line(9.8, 9.5, 14.2, 11, "edge.thin"), line(9.8, 12.5, 14.2, 14, "edge.thin")] + badge_plus())
    I["cam_facing"] = ("Frezowanie czołowe", "cam",
                       box(0, 0, 0, 11, 11, 3.5, "body", (12, 12))
                       + [pline([P(0.5, 1, 3.6, (12, 12)), P(10.5, 1, 3.6, (12, 12)), P(10.5, 4, 3.6, (12, 12)), P(0.5, 4, 3.6, (12, 12)),
                                 P(0.5, 7, 3.6, (12, 12)), P(10.5, 7, 3.6, (12, 12)), P(10.5, 10, 3.6, (12, 12)), P(0.5, 10, 3.6, (12, 12))], "path")])
    I["cam_helix"] = ("Helisa", "cam",
                      [path("M5 %s A7 2.4 0 0 1 19 %s" % (y, y - 2.6), "path.back") for y in (19.5, 14.5, 9.5)]
                      + [path("M19 %s A7 2.4 0 0 1 5 %s" % (y, y + 2.4), "path") for y in (16.9, 11.9, 6.9)]
                      + [line(12, 2, 12, 22, "axis")])
    I["cam_adaptive"] = ("Adaptacyjnie", "cam",
                         [path("M2 19 C4 13, 8 21, 9 15 C10 9, 4 11, 6 8 C8 4, 12 13, 14 8 C16 3, 10 4, 13 3 M14 8 C15.5 4.5, 21 6, 21.5 11",
                               "path")])
    I["cam_slot"] = ("Rowek", "cam", [path("M3 8 H21 V16 H3 Z", "body.flat"), path("M6.5 10.2 H17.5 A1.8 1.8 0 0 1 17.5 13.8 H6.5 A1.8 1.8 0 0 1 6.5 10.2 Z", "cut.top"),
                                      line(6.5, 12, 17.5, 12, "path")])
    I["cam_thread"] = ("Frezowanie gwintów", "cam",
                       [path("M4 4 H20 V20 H4 Z", "body.flat"), circle(12, 12, 5.8, "cut.top")]
                       + [path("M%s 12 A%s %s 0 1 1 %s 12.01" % (12 - r_, r_, r_, 12 - r_), "path") for r_ in (4.6,)]
                       + [path("M8.6 12 A3.4 3.4 0 1 1 8.6 12.01", "path.back")])
    I["cam_engrave"] = ("Grawerowanie", "cam", [path("M3 6 H21 V18 H3 Z", "body.flat"),
                                                path("M6 15.5 L9 8.5 L12 15.5 M7.3 12.6 H10.7 M14 8.5 V15.5 H18", "path")])
    I["cam_deburr"] = ("Gratowanie", "cam",
                       box(0, 0, 0, 10, 10, 6, "body", (12, 11.5)) + [line(*P(10, 0, 6, (12, 11.5)), *P(10, 10, 6, (12, 11.5)), "path.thick")])
    I["cam_vcarve"] = ("Wycięcie V", "cam", [path("M3 7 H21 V18 H3 Z", "body.flat"), poly(pts(8, 7, 16, 7, 12, 14.5), "cut.top"),
                                            path("M12 2 V14.5", "path")])
    o = (12, 11)
    I["cam_pocket3d"] = ("Kieszeń 3D", "cam",
                         box(0, 0, 0, 11, 11, 5, "body", o)
                         + [path("M%s %s Q%s %s %s %s Q%s %s %s %s Z" % (*P(1.5, 1.5, 5, o), *P(5.5, 5.5, 0.5, o), *P(9.5, 1.5, 5, o),
                                                                       *P(9.5, 9.5, 5, o), *P(1.5, 9.5, 5, o)), "cut.top"),
                            path("M%s %s Q%s %s %s %s" % (*P(2.5, 5.5, 4.8, o), *P(5.5, 5.5, 1.5, o), *P(8.5, 5.5, 4.8, o)), "path")])
    I["cam_op_copy"] = ("Kopiuj operację", "cam", [path("M3 3 H14 V14 H3 Z", "body.flat"), path("M4.5 10 C6.5 6, 9 9, 12 5", "path"),
                                                   path("M10 10 H21 V21 H10 Z", "add.flat"), path("M11.5 17 C13.5 13, 16 16, 19 12", "path")])
    I["cam_array"] = ("Szyk operacji", "cam", [path("M2.5 9 C4 6, 6 9, 7.5 6", "path"), path("M9.5 9 C11 6, 13 9, 14.5 6", "path"),
                                               path("M16.5 9 C18 6, 20 9, 21.5 6", "path"), arrow(3, 15.5, 21, 15.5, "accent", 2.2)])
    I["cam_simple_copy"] = ("Prosta kopia", "cam", [path("M3 3 H14 V14 H3 Z", "body.flat"), path("M10 10 H21 V21 H10 Z", "add.flat")])
    I["cam_dressup"] = ("Modyfikacja ścieżki", "cam", [path("M2.5 18 L8 12 L12 15 L20.5 5.5", "path"),
                                                      path("M2.5 18 Q8 9 12 12.5 T 20.5 5.5", "accent")])

    # ===================== ZŁOŻENIA ============================================
    I["asm_explode"] = ("Widok rozstrzelony", "assembly",
                        box(0, 0, 0, 7, 7, 3, "add", (12, 5.5)) + box(0, 0, 0, 7, 7, 3, "body", (12, 15))
                        + [arrow(4, 11.5, 4, 5, "joint", 2.0), arrow(20, 11.5, 20, 5, "joint", 2.0)])
    I["asm_snapshot"] = ("Migawka złożenia", "assembly",
                         [path("M3 8 H7 L9 5.5 H15 L17 8 H21 V19 H3 Z", "body.left"), circle(12, 13.5, 3.9, "lens.fill")])
    I["asm_simulation"] = ("Symulacja złożenia", "assembly",
                           [path("M4 11 H12 A3 3 0 0 1 12 17 H4 A3 3 0 0 1 4 11 Z", "body.flat"),
                            circle(12, 14, 2.2, "joint.mark")] + badge_play_small())
    I["asm_bom"] = ("Zestawienie części (BOM)", "assembly",
                    doc() + [circle(8.5, 11, 1, "point"), circle(8.5, 14, 1, "point"), circle(8.5, 17, 1, "point"),
                             line(10.5, 11, 15.5, 11, "edge.thin"), line(10.5, 14, 15.5, 14, "edge.thin"), line(10.5, 17, 15.5, 17, "edge.thin")])
    I["asm_ground"] = ("Uziemienie (unieruchom)", "assembly",
                       box(0, 0, 0, 7, 7, 5, "body", (12, 6)) + [line(12, 14.5, 12, 17, "joint"), line(5, 17, 19, 17, "joint"),
                                                               line(7.5, 19.3, 16.5, 19.3, "joint"), line(10, 21.6, 14, 21.6, "joint")])
    I["joint_rigid_group"] = ("Grupa sztywna", "assembly",
                              box(0, 0, 0, 5, 5, 4, "body", (8, 9)) + box(0, 0, 0, 5, 5, 4, "add", (16, 13))
                              + [path("M2.5 6 V3 H6 M18 3 H21.5 V6 M21.5 18 V21 H18 M6 21 H2.5 V18", "joint")])
    I["joint_cylindrical"] = ("Złącze cylindryczne", "assembly",
                              cyl(3, 8, "body", (9, 17)) + [line(9, 1.5, 9, 22.5, "axis")]
                              + arc_arrow(9, 10, 6.5, 20, 160, "joint") + [arrow(17.5, 15, 17.5, 4, "joint", 2.0)])
    I["joint_ball"] = ("Złącze kuliste", "assembly",
                       [path("M3 20 H12 V15", "body.thick"), circle(12, 11, 4.5, "sphere"), path("M9.5 7.5 A4.5 4.5 0 0 1 15.5 8", "edge.thin"),
                        line(12, 11, 20, 3, "body.thick")])
    I["joint_distance"] = ("Złącze: odległość", "assembly",
                           [path("M2.5 6 H8 V18 H2.5 Z", "body.flat"), path("M16 6 H21.5 V18 H16 Z", "add.flat"),
                            arrow(12, 12, 8.6, 12, "joint", 1.8), arrow(12, 12, 15.4, 12, "joint", 1.8)])
    I["joint_parallel"] = ("Złącze: równoległość", "assembly",
                           [poly(pts(3, 15, 13, 5, 15.5, 7.5, 5.5, 17.5), "body.flat"), poly(pts(9, 19.5, 19, 9.5, 21.5, 12, 11.5, 22), "add.flat"),
                            line(14.5, 15.3, 16.4, 13.4, "joint.line"), line(16.6, 17.4, 18.5, 15.5, "joint.line")])
    I["joint_perpendicular"] = ("Złącze: prostopadłość", "assembly",
                                [path("M3 17 H21 V20.5 H3 Z", "body.flat"), path("M10 3 H13.5 V17 H10 Z", "add.flat"),
                                 path("M13.5 13 H17.5 V17", "joint.line")])
    I["joint_angle"] = ("Złącze: kąt", "assembly",
                        [path("M3 17 H21 V20.5 H3 Z", "body.flat"), poly(pts(3.5, 17, 6, 17, 18, 5, 15.6, 2.6), "add.flat")]
                        + arc_arrow(4.8, 17, 9, -2, -40, "joint", 1.9))
    I["joint_rack_pinion"] = ("Zębatka i koło", "assembly",
                              [path("M2.5 18 H21.5 V21.5 H2.5 Z", "body.flat")]
                              + [poly(pts(x, 18, x + 1.2, 15.8, x + 2.4, 18), "body.flat") for x in (3, 6.5, 10, 13.5, 17)]
                              + [circle(12, 9.5, 5.3, "add.top"), circle(12, 9.5, 1.5, "joint.mark")])
    I["joint_screw"] = ("Złącze śrubowe", "assembly",
                        [path("M9 3 H15 V21 H9 Z", "body.flat")] + [line(9, y, 15, y - 1.6, "edge.thin") for y in (6, 9, 12, 15, 18, 21)]
                        + arc_arrow(12, 12, 7.8, -60, 60, "joint", 2.0))
    I["joint_gears"] = ("Koła zębate", "assembly",
                        [poly(_gear(8.5, 14, 5.6, 4.4, 10), "body.flat"), poly(_gear(17, 7.5, 4.4, 3.4, 8), "add.flat"),
                         circle(8.5, 14, 1.3, "joint.mark"), circle(17, 7.5, 1.1, "joint.mark")])
    I["joint_belt"] = ("Pas", "assembly",
                       [circle(7, 13, 4.2, "body.flat"), circle(17.5, 9, 3, "add.flat"),
                        line(5.4, 9.1, 16.4, 6.2, "joint"), line(8.6, 16.9, 18.6, 11.8, "joint")])
    from iconset_cam import cam_icons  # CAM w wersji 2 (blok + narzędzie + ścieżka)
    from iconset_wb import wb_icons  # TechDraw, Draft, FEM
    return wb_icons(cam_icons(I))


def badge_play_small():
    return [circle(18.2, 18.2, 4.6, "badge"), poly([(16.9, 16.0), (16.9, 20.4), (20.6, 18.2)], "glyph.fill")]


def _gear(cx, cy, r_out, r_in, teeth):
    out = []
    for i in range(teeth * 2):
        a0 = math.radians(i * 180 / teeth - 7)
        a1 = math.radians(i * 180 / teeth + 7)
        r = r_out if i % 2 == 0 else r_in
        out += [(round(cx + r * math.cos(a0), 2), round(cy + r * math.sin(a0), 2)),
                (round(cx + r * math.cos(a1), 2), round(cy + r * math.sin(a1), 2))]
    return out
