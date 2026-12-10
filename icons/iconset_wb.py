# -*- coding: utf-8 -*-
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
"""Ikony zakładek TechDraw, Draft i FEM (styl „Bryła 3D”, te same role co reszta zestawu).

TechDraw: arkusz rysunku (biały, z ramką i tabelką) + to, co na nim powstaje.
Draft: rysunek 2D na płaszczyźnie roboczej – niebieskie linie szkicu, akcent = strzałki operacji.
FEM: szara bryła + warunki brzegowe (czerwone siły, kreskowane utwierdzenie), siatka, wyniki w kolorach."""

import math

from iconkit import P, arrow, badge_plus, box, circle, ellipse, line, path, pline, poly
from iconset_more import _gear, arc_arrow, badge_play_small, pts


# --------------------------------------------------------------------------- #
# wspólne kształty
# --------------------------------------------------------------------------- #
def page(x0=2.5, y0=5, x1=21.5, y1=19, block=True):
    """Arkusz rysunku: kartka, ramka, tabelka rysunkowa w prawym dolnym rogu."""
    out = [path("M%s %s H%s V%s H%s Z" % (x0, y0, x1, y1, x0), "file"),
           path("M%s %s H%s V%s H%s Z" % (x0 + 1.4, y0 + 1.4, x1 - 1.4, y1 - 1.4, x0 + 1.4), "edge.thin")]
    if block:
        bx = x1 - 1.4 - (x1 - x0) * 0.36
        out.append(path("M%s %s H%s V%s" % (bx, y1 - 1.4, bx, y1 - 4.2, ) + " H%s" % (x1 - 1.4), "edge.thin"))
    return out


def hatch(x0, y0, x1, y1, step=2.2, role="edge.thin"):
    """Kreskowanie prostokąta liniami pod 45°."""
    out = []
    w, h = x1 - x0, y1 - y0
    t = step
    while t < w + h:
        ax, ay = x0 + max(0, t - h), y1 - min(t, h)
        bx, by = x0 + min(t, w), y1 - max(0, t - w)
        out.append(line(round(ax, 2), round(ay, 2), round(bx, 2), round(by, 2), role))
        t += step
    return out


def ground(x0, x1, y):
    """Utwierdzenie: linia podłoża z kreskowaniem pod spodem."""
    return [line(x0, y, x1, y, "edge.thick")] + [line(x, y + 0.2, x - 2, y + 2.4, "edge.thin")
                                                 for x in [x0 + 2 + 2.6 * i for i in range(int((x1 - x0 - 1) / 2.6))]]


def text_lines(x0, y0, x1, n=3, gap=2.6):
    return [line(x0, y0 + i * gap, x1 - (i == n - 1) * (x1 - x0) * 0.35, y0 + i * gap, "edge.thick") for i in range(n)]


def square(cx, cy, s, role):
    return poly([(cx - s, cy - s), (cx + s, cy - s), (cx + s, cy + s), (cx - s, cy + s)], role)


def badge_x():
    return [circle(18.2, 18.2, 4.6, "rec"), line(16.6, 16.6, 19.8, 19.8, "glyph"), line(19.8, 16.6, 16.6, 19.8, "glyph")]


def beam(o=(12, 13), length=13, w=4, h=4, kind="body"):
    return box(0, 0, 0, length, w, h, kind, o)


# --------------------------------------------------------------------------- #
def wb_icons(I):
    # ============================ TECHDRAW ===================================
    I["td_page"] = ("Nowa strona", "file", page() + badge_plus())
    I["td_template"] = ("Strona z szablonu", "file",
                        page(block=False) + [poly([(13.2, 13.6), (20.1, 13.6), (20.1, 17.6), (13.2, 17.6)], "datum.flat"),
                                             line(13.2, 15.6, 20.1, 15.6, "edge.thin"),
                                             line(16.6, 13.6, 16.6, 17.6, "edge.thin")])
    I["td_redraw"] = ("Przerysuj stronę", "file", page() + arc_arrow(10.5, 12, 4.2, -150, 140, "accent", 2.0))
    I["td_print"] = ("Drukuj", "file",
                     [path("M7 3 H17 V9 H7 Z", "file"), path("M3 9 H21 V17 H3 Z", "body.flat"),
                      path("M7 14 H17 V21.5 H7 Z", "file"), line(9, 17, 15, 17, "edge.thin"), line(9, 19.2, 14, 19.2, "edge.thin"),
                      circle(18.3, 11.6, 0.9, "accent.fill")])
    o = (15.2, 11.6)
    I["td_view"] = ("Widok rysunkowy", "file",
                    page(2, 6.5, 16.5, 20.5, block=False) + [poly([(4.5, 12), (10, 12), (10, 17.5), (4.5, 17.5)], "sketch")]
                    + box(0, 0, 0, 5, 5, 4.5, "body", o))
    I["td_section"] = ("Widok przekroju", "file",
                       [poly([(4, 7), (12, 7), (12, 17), (4, 17)], "body.flat"),
                        poly([(12, 7), (20, 7), (20, 17), (12, 17)], "cut.flat")]
                       + hatch(12, 7, 20, 17, 2.4, "cut.edge")
                       + [line(12, 3, 12, 21, "cut.dash"), arrow(12, 3.2, 7.5, 3.2, "cut.line", 2.0),
                          arrow(12, 20.8, 7.5, 20.8, "cut.line", 2.0)])
    I["td_detail"] = ("Widok szczegółu", "file",
                      [poly([(3, 6), (13, 6), (13, 14), (8, 14), (8, 19), (3, 19)], "body.flat"),
                       circle(16, 9.5, 5.6, "lens.fill"), path("M10.4 9.5 H16 V15.1", "edge.thick"),
                       line(12.1, 13.4, 9.5, 16, "lens")])
    I["td_broken"] = ("Widok z przerwaniem", "file",
                      [poly(pts(2.5, 9, 10.5, 9, 9, 11, 11, 13, 9.5, 15, 2.5, 15), "body.flat"),
                       poly(pts(13.5, 9, 21.5, 9, 21.5, 15, 14.5, 15, 16, 13, 14, 11), "body.flat"),
                       pline(pts(10.5, 6.5, 9, 9, 11, 13, 9.5, 17.5), "cut.line"),
                       pline(pts(13.5, 6.5, 14, 11, 16, 13, 14.5, 17.5), "cut.line")])
    I["td_stack"] = ("Kolejność widoków", "file",
                     [path("M3 9 H14 V20 H3 Z", "file"), path("M8 4 H19 V15 H8 Z", "body.flat"),
                      arrow(20.5, 21, 20.5, 15.5, "accent", 2.0)])
    I["td_dim_radius"] = ("Wymiar promienia", "constraint",
                          [path("M4 20 A14 14 0 0 1 18 6", "sketch"), circle(18, 20, 1.3, "point"),
                           arrow(18, 20, 8.4, 10.4, "con", 2.2), line(12.4, 14.6, 12.4, 14.6, "con")])
    I["td_dim_diameter"] = ("Wymiar średnicy", "constraint",
                            [circle(12, 12, 8, "sketch"), arrow(12, 12, 6.6, 17.4, "con", 2.0),
                             arrow(12, 12, 17.4, 6.6, "con", 2.0)])
    I["td_dim_angle"] = ("Wymiar kąta", "constraint",
                         [line(4, 19, 20, 19, "sketch"), line(4, 19, 16.5, 6.5, "sketch"), circle(4, 19, 1.3, "point")]
                         + arc_arrow(4, 19, 10, -44, -4, "con", 2.0))
    I["td_balloon"] = ("Dymek", "constraint",
                       [circle(14.5, 9, 5.5, "sketch"), line(10.6, 12.9, 5, 19, "sketch"), circle(5, 19, 1.5, "point"),
                        path("M13.3 7 L14.9 5.9 V12.1", "edge.thick")])
    I["td_line_style"] = ("Styl linii", "file",
                          [line(4, 7, 20, 7, "body.thick"), line(4, 12, 20, 12, "edge.thin"), line(4, 17, 20, 17, "sketch.dash")])
    I["td_centerline"] = ("Osie okręgu", "file",
                          [circle(12, 12, 6.5, "sketch"), line(2.5, 12, 21.5, 12, "axis"), line(12, 2.5, 12, 21.5, "axis")])
    I["td_thread"] = ("Gwint", "file",
                      [circle(12, 12, 5, "sketch"), path("M12 4.2 A7.8 7.8 0 1 1 4.2 12", "edge.thick"),
                       line(2.5, 12, 21.5, 12, "axis"), line(12, 2.5, 12, 21.5, "axis")])
    I["td_vertex"] = ("Wierzchołek pomocniczy", "file",
                      [line(4, 19, 20, 5, "sketch.thin"), circle(12, 12, 2.6, "point.open"),
                       line(12, 7, 12, 17, "con.thin"), line(7, 12, 17, 12, "con.thin")])
    I["td_cosmetic_line"] = ("Linia pomocnicza", "file",
                             [line(5, 18.5, 19, 5.5, "sketch.dash"), circle(5, 18.5, 1.9, "point.open"),
                              circle(19, 5.5, 1.9, "point.open")])
    I["td_export"] = ("Eksport strony", "file",
                      page(2, 4, 16, 18) + [arrow(9, 11, 21.5, 19.5, "accent", 2.4)])
    I["td_frame"] = ("Ramki", "file",
                     [path("M2.5 5 H21.5 V19 H2.5 Z", "file"), path("M5 7.5 H19 V16.5 H5 Z", "sketch.dash")])
    I["td_hatch"] = ("Kreskowanie", "file",
                     [poly([(4, 5), (20, 5), (20, 19), (4, 19)], "body.flat")] + hatch(4, 5, 20, 19, 2.6, "edge.thin"))
    I["td_text"] = ("Tekst", "file",
                    [path("M3 5 H21 V19 H3 Z", "file")] + text_lines(6, 9, 18, 3, 3.2))
    I["td_leader"] = ("Linia odniesienia", "file",
                      [arrow(13, 7.5, 4, 18.5, "sketch", 2.4), line(13, 7.5, 21, 7.5, "sketch"),
                       line(14, 4.6, 20.5, 4.6, "edge.thick")])
    I["td_weld"] = ("Symbol spawalniczy", "file",
                    [line(3, 15, 21, 15, "edge.thick"), poly([(9, 15), (12, 9.5), (15, 15)], "cut.flat"),
                     line(3, 15, 3, 8, "edge.thick"), arrow(3, 15, 8, 20.5, "edge.thick", 2.0)])
    I["td_finish"] = ("Chropowatość", "file",
                      [pline(pts(4, 13, 8, 20, 15, 4, 21, 4), "edge.thick"), line(4, 13, 11.5, 13, "edge.thin")])
    I["td_fit"] = ("Pasowanie", "file",
                   [circle(9, 12, 5.5, "sketch"), line(4.5, 17, 13.5, 7, "sketch"),
                    line(16, 8, 21, 8, "edge.thick"), line(16, 12, 21, 12, "edge.thick"), line(18.5, 9.5, 18.5, 14.5, "edge.thin"),
                    line(16, 16, 21, 16, "edge.thick")])

    # ============================== DRAFT ====================================
    I["dr_ellipse"] = ("Elipsa", "sketch", [ellipse(12, 12, 8.5, 5.2, "sketch"), circle(12, 12, 1.3, "point")])
    I["dr_bezier"] = ("Krzywa Béziera", "sketch",
                      [line(4, 19, 7, 5, "con.thin"), line(20, 5, 17, 19, "con.thin"),
                       path("M4 19 C 7 5, 17 19, 20 5", "sketch"), circle(4, 19, 1.5, "point"), circle(20, 5, 1.5, "point"),
                       square(7, 5, 1.4, "point.open"), square(17, 19, 1.4, "point.open")])
    I["dr_shapestring"] = ("Kształt z tekstu", "sketch",
                           [poly(pts(3, 20, 9.5, 4, 14.5, 4, 21, 20, 16.6, 20, 15.3, 16.5, 8.7, 16.5, 7.4, 20), "add.flat"),
                            poly(pts(10, 13, 12, 7.5, 14, 13), "file")])
    I["dr_text"] = ("Tekst", "sketch",
                    [line(5, 5, 19, 5, "arrow.bold"), line(12, 5, 12, 19, "arrow.bold"), line(9, 19, 15, 19, "arrow.bold"),
                     line(5, 5, 5, 8, "arrow.bold"), line(19, 5, 19, 8, "arrow.bold")])
    I["dr_label"] = ("Etykieta", "sketch",
                     [path("M10.5 3.5 H21 V11 H10.5 Z", "file"), line(12.5, 6, 19, 6, "edge.thin"), line(12.5, 8.6, 17, 8.6, "edge.thin"),
                      arrow(10.5, 11, 4, 19.5, "sketch", 2.4)])
    I["dr_move"] = ("Przesuń", "modify",
                    [poly([(3, 12), (11, 12), (11, 20), (3, 20)], "sketch.dash"),
                     poly([(12, 4), (20, 4), (20, 12), (12, 12)], "sketch", fill=True),
                     arrow(7, 16, 15, 8.2, "accent", 2.4)])
    def rot(px, py, pts_, deg):
        c, sn = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        return [(round(px + (x - px) * c - (y - py) * sn, 2), round(py + (x - px) * sn + (y - py) * c, 2)) for x, y in pts_]

    rect = [(5, 19), (17, 19), (17, 13.5), (5, 13.5)]
    I["dr_rotate"] = ("Obróć", "modify",
                      [poly(rect, "sketch.dash"), poly(rot(5, 19, rect, -40), "sketch", fill=True), circle(5, 19, 1.6, "point")]
                      + arc_arrow(5, 19, 15.5, -8, -52, "accent", 2.2))
    I["dr_scale"] = ("Skaluj", "modify",
                     [poly([(3, 13), (11, 13), (11, 21), (3, 21)], "sketch.dash"),
                      poly([(3, 3), (21, 3), (21, 21), (3, 21)], "sketch"), circle(3, 21, 1.5, "point"),
                      arrow(9, 15, 17.5, 6.5, "accent", 2.4)])
    I["dr_stretch"] = ("Rozciągnij", "modify",
                       [poly([(3, 7), (11, 7), (11, 17), (3, 17)], "sketch.dash"),
                        poly([(3, 7), (20, 7), (20, 17), (3, 17)], "sketch"), arrow(12, 12, 19, 12, "accent", 2.2)])
    I["dr_edit"] = ("Edytuj węzły", "sketch",
                    [pline(pts(3.5, 18, 8, 6, 15, 15, 20.5, 5), "sketch")]
                    + [square(x, y, 1.6, "point.open") for x, y in ((3.5, 18), (8, 6), (15, 15), (20.5, 5))])
    I["dr_join"] = ("Połącz", "modify",
                    [pline(pts(3, 18, 11, 12), "sketch"), pline(pts(13, 12, 21, 6), "sketch"),
                     circle(12, 12, 2.2, "accent.dot")])
    I["dr_split"] = ("Rozdziel", "modify",
                     [line(3, 12, 10, 12, "sketch"), line(14, 12, 21, 12, "sketch"),
                      line(12, 5, 12, 19, "cut.dash"), circle(10, 12, 1.4, "point"), circle(14, 12, 1.4, "point")])
    I["dr_upgrade"] = ("Ulepsz kształt", "modify",
                       [poly([(3, 10), (13, 10), (13, 20), (3, 20)], "add.flat"), arrow(18, 20, 18, 4, "accent", 2.4),
                        pline(pts(3, 10, 3, 20, 13, 20), "sketch")])
    I["dr_downgrade"] = ("Rozbij kształt", "modify",
                         [line(3, 9, 13, 9, "sketch"), line(14, 10, 14, 20, "sketch"), line(3, 21, 12, 21, "sketch"),
                          line(2, 10, 2, 19.5, "sketch"), arrow(19, 4, 19, 20, "accent", 2.4)])
    o = (12, 9)
    I["dr_2dview"] = ("Widok 2D kształtu", "modify",
                      box(0, 0, 0, 6, 6, 4.5, "body", o)
                      + [poly([P(0, 0, -6.5, o), P(6, 0, -6.5, o), P(6, 6, -6.5, o), P(0, 6, -6.5, o)], "sketch"),
                         line(*P(6, 6, 0, o), *P(6, 6, -5.2, o), "con.dash")])
    I["dr_layers"] = ("Warstwy", "file",
                      [poly(pts(12, 13, 21, 17, 12, 21, 3, 17), "body.flat"),
                       poly(pts(12, 8, 21, 12, 12, 16, 3, 12), "add.flat"),
                       poly(pts(12, 3, 21, 7, 12, 11, 3, 7), "datum.flat")])
    I["dr_group"] = ("Grupa", "file",
                     [path("M2.5 6 H9.5 L11.5 8.5 H21.5 V19.5 H2.5 Z", "file"), line(2.5, 10.5, 21.5, 10.5, "edge.thin")])
    o = (12, 12.5)
    I["dr_wireframe"] = ("Tryb wyświetlania", "modify",
                         [pline([P(0, 0, 7, o), P(8, 0, 7, o), P(8, 8, 7, o), P(0, 8, 7, o), P(0, 0, 7, o)], "edge.thick"),
                          pline([P(8, 0, 0, o), P(8, 8, 0, o), P(0, 8, 0, o)], "edge.thick"),
                          line(*P(8, 0, 0, o), *P(8, 0, 7, o), "edge.thick"), line(*P(8, 8, 0, o), *P(8, 8, 7, o), "edge.thick"),
                          line(*P(0, 8, 0, o), *P(0, 8, 7, o), "edge.thick"),
                          pline([P(0, 8, 0, o), P(0, 0, 0, o), P(8, 0, 0, o)], "sketch.dash"),
                          line(*P(0, 0, 0, o), *P(0, 0, 7, o), "sketch.dash")])
    I["dr_grid"] = ("Siatka", "sketch",
                    [line(3, y, 21, y, "sketch.thin") for y in (5, 9.5, 14, 18.5)]
                    + [line(x, 3, x, 21, "sketch.thin") for x in (5, 9.5, 14, 18.5)])
    I["dr_snap"] = ("Przyciąganie", "sketch",
                    [circle(12, 12, 6.5, "sketch"), line(12, 2.5, 12, 8, "con"), line(12, 16, 12, 21.5, "con"),
                     line(2.5, 12, 8, 12, "con"), line(16, 12, 21.5, 12, "con"), circle(12, 12, 1.5, "con.mark")])
    I["dr_snap_end"] = ("Przyciągaj do końca", "sketch",
                        [line(4, 19, 17, 7, "sketch"), square(17, 7, 2.6, "con.mark")])
    I["dr_snap_mid"] = ("Przyciągaj do środka odcinka", "sketch",
                        [line(3, 19, 21, 5, "sketch"), poly(pts(12, 8.4, 15.4, 14.6, 8.6, 14.6), "con.mark")])
    I["dr_snap_center"] = ("Przyciągaj do środka", "sketch",
                           [circle(12, 12, 7.5, "sketch"), line(9, 12, 15, 12, "con"), line(12, 9, 12, 15, "con")])
    I["dr_snap_intersection"] = ("Przyciągaj do przecięcia", "sketch",
                                 [line(4, 4, 20, 20, "sketch"), line(4, 20, 20, 4, "sketch"), circle(12, 12, 3.2, "con")])
    I["dr_snap_perp"] = ("Przyciągaj prostopadle", "sketch",
                         [line(3, 19, 21, 19, "sketch"), line(12, 19, 12, 4, "sketch"), pline(pts(12, 15, 16, 15, 16, 19), "con")])

    # =============================== FEM =====================================
    o = (9, 12)
    I["fem_analysis"] = ("Nowa analiza", "inspect",
                         [line(3, 5, 3, 19, "edge.thick")] + [line(3, y, 1, y + 2, "edge.thin") for y in (6, 9, 12, 15)]
                         + [poly([(3, 9.5), (19, 9.5), (19, 13.5), (3, 13.5)], "body.flat"),
                            arrow(17, 2.5, 17, 9, "force", 2.2)] + badge_plus())
    I["fem_material"] = ("Materiał", "inspect",
                         [circle(12, 12, 8, "sphere"), ellipse(9.4, 8.8, 2.6, 1.6, "file"),
                          path("M5.6 15.5 A8 8 0 0 0 18.6 16.6", "edge.thin")])
    o = (12, 12.5)
    I["fem_reinforced"] = ("Materiał zbrojony", "inspect",
                           box(0, 0, 0, 10, 10, 7, "body", o)
                           + [circle(*P(z_x, 10, z, o), 1.2, "accent.dot") for z_x, z in ((2.5, 1.8), (7.5, 1.8), (2.5, 5.2), (7.5, 5.2))]
                           + [line(*P(10, 2, 1.8, o), *P(10, 9, 1.8, o), "accent"), line(*P(10, 2, 5.2, o), *P(10, 9, 5.2, o), "accent")])
    I["fem_fluid"] = ("Materiał płynu", "inspect",
                      [path("M12 2.5 C 15.5 8, 19 11.5, 19 15 A7 7 0 0 1 5 15 C 5 11.5, 8.5 8, 12 2.5 Z", "add.flat"),
                       path("M8.6 15.2 A3.6 3.6 0 0 0 12 18.6", "file")])
    I["fem_beam"] = ("Przekrój belki", "inspect",
                     [poly(pts(4, 3.5, 20, 3.5, 20, 7, 14, 7, 14, 17, 20, 17, 20, 20.5, 4, 20.5, 4, 17, 10, 17, 10, 7, 4, 7),
                           "body.flat")])
    o = (12, 12)
    I["fem_fixed"] = ("Utwierdzenie", "inspect",
                      box(0, 0, 0, 8, 8, 6, "body", (12, 10)) + ground(2.5, 21.5, 20))
    I["fem_displacement"] = ("Przemieszczenie", "inspect",
                             box(0, 0, 0, 7, 7, 5.5, "body", (9.5, 13))
                             + [poly([P(0, 0, 5.5, (16, 7)), P(7, 0, 5.5, (16, 7)), P(7, 7, 5.5, (16, 7)), P(0, 7, 5.5, (16, 7))],
                                     "sketch.dash"),
                                arrow(9.5, 12.5, 16, 6.5, "accent", 2.2)])
    I["fem_force"] = ("Siła", "inspect", box(0, 0, 0, 9, 9, 6, "body", (12, 12)) + [arrow(12, 1.5, 12, 9.6, "force", 2.6)])
    I["fem_pressure"] = ("Ciśnienie", "inspect",
                         box(0, 0, 0, 10, 10, 5, "body", (12, 13))
                         + [arrow(x, 2, x, y, "force", 2.0) for x, y in ((6, 9), (12, 11.2), (18, 9))])
    I["fem_contact"] = ("Kontakt", "inspect",
                        box(0, 0, 0, 6, 6, 5, "body", (7.5, 12)) + box(0, 0, 0, 6, 6, 5, "add", (16.5, 12))
                        + [line(12, 8, 12, 19, "accent")])
    I["fem_spring"] = ("Sprężyna", "inspect",
                       [pline(pts(12, 2.5, 12, 5, 8, 6.5, 16, 9, 8, 11.5, 16, 14, 12, 15.5, 12, 17), "edge.thick")]
                       + ground(4, 20, 18.5))
    I["fem_centrif"] = ("Siła odśrodkowa", "inspect",
                        [line(12, 2, 12, 22, "axis")] + box(0, 0, 0, 6, 6, 5, "body", (12, 13.5))
                        + arc_arrow(12, 12, 9, 200, 340, "force", 2.0))
    I["fem_gravity"] = ("Grawitacja", "inspect",
                        box(0, 0, 0, 8, 8, 5.5, "body", (10, 11)) + [arrow(19.5, 3, 19.5, 20.5, "force", 2.6)])
    I["fem_temperature"] = ("Temperatura", "inspect",
                            [path("M9.5 15 V5 A2.5 2.5 0 0 1 14.5 5 V15 A4.5 4.5 0 1 1 9.5 15 Z", "file"),
                             circle(12, 18.2, 2.6, "rec"), line(12, 16, 12, 8, "cut.line"),
                             line(16.5, 6, 19, 6, "edge.thin"), line(16.5, 9, 19, 9, "edge.thin"), line(16.5, 12, 19, 12, "edge.thin")])
    I["fem_heatflux"] = ("Strumień ciepła", "inspect",
                         box(0, 0, 0, 10, 10, 4, "body", (12, 14))
                         + [path("M%s 2 q 1.6 1.6 0 3.2 q -1.6 1.6 0 3.2" % x, "force") for x in (7, 12, 17)]
                         + [arrow(x, 8.4, x, 10.2, "force", 1.6) for x in (7, 12, 17)])
    I["fem_heat_source"] = ("Źródło ciepła", "inspect",
                            box(0, 0, 0, 10, 10, 6, "body", (12, 13))
                            + [path("M12 3 C 14.5 6, 16 7.5, 15.5 10 A3.6 3.6 0 0 1 8.5 10 C 8.5 8, 10 7.5, 10.4 5.5 "
                                    "C 11.6 6.6, 12.2 5, 12 3 Z", "sun")])
    I["fem_flow"] = ("Przepływ", "inspect",
                     [path("M3 %s C 8 %s, 14 %s, 19 %s" % (y, y - 3, y + 3, y), "accent") for y in (6, 12, 18)]
                     + [pline(pts(17.4, y - 1.6, 20, y, 17.4, y + 1.6), "accent") for y in (6, 12, 18)])
    I["fem_em"] = ("Warunek elektromagnetyczny", "inspect",
                   [poly(pts(13.5, 2, 5, 13.5, 11, 13.5, 9.5, 22, 19, 9.5, 13, 9.5), "sun")])
    o = (12, 11.5)
    mesh = []  # siatka trójkątów: linie co 5 mm + przekątne na górze i bokach
    for t in (5,):
        mesh += [line(*P(t, 0, 7, o), *P(t, 10, 7, o), "edge.thin"), line(*P(0, t, 7, o), *P(10, t, 7, o), "edge.thin"),
                 line(*P(10, t, 0, o), *P(10, t, 7, o), "edge.thin"), line(*P(t, 10, 0, o), *P(t, 10, 7, o), "edge.thin")]
    mesh += [line(*P(0, 10, 3.5, o), *P(10, 10, 3.5, o), "edge.thin"), line(*P(10, 0, 3.5, o), *P(10, 10, 3.5, o), "edge.thin")]
    for a0, b0 in ((0, 0), (5, 0), (0, 5), (5, 5)):
        mesh.append(line(*P(a0, b0, 7, o), *P(a0 + 5, b0 + 5, 7, o), "edge.thin"))
    for t in (0, 5):
        mesh += [line(*P(10, t, 0, o), *P(10, t + 5, 3.5, o), "edge.thin"), line(*P(10, t, 3.5, o), *P(10, t + 5, 7, o), "edge.thin"),
                 line(*P(t, 10, 0, o), *P(t + 5, 10, 3.5, o), "edge.thin"), line(*P(t, 10, 3.5, o), *P(t + 5, 10, 7, o), "edge.thin")]
    I["fem_mesh"] = ("Siatka MES", "inspect", box(0, 0, 0, 10, 10, 7, "body", o) + mesh)
    I["fem_mesh_region"] = ("Zagęszczenie siatki", "inspect",
                            box(0, 0, 0, 10, 10, 7, "body", o) + mesh
                            + [line(*P(2.5, 0, 7, o), *P(2.5, 5, 7, o), "accent.thin"),
                               line(*P(0, 2.5, 7, o), *P(5, 2.5, 7, o), "accent.thin"),
                               line(*P(0, 2.5, 7, o), *P(2.5, 5, 7, o), "accent.thin"),
                               line(*P(2.5, 0, 7, o), *P(5, 2.5, 7, o), "accent.thin"),
                               pline([P(0, 0, 7, o), P(5, 0, 7, o), P(5, 5, 7, o), P(0, 5, 7, o), P(0, 0, 7, o)], "accent.thin"),
                               line(*P(0, 0, 7, o), *P(5, 5, 7, o), "accent.thin")])
    I["fem_solver"] = ("Solver", "inspect", [poly(_gear(12, 12, 8.5, 6.4, 10), "body.flat"), circle(12, 12, 3, "file")])
    I["fem_run"] = ("Uruchom solver", "inspect",
                    [poly(_gear(10, 10, 7.5, 5.6, 9), "body.flat"), circle(10, 10, 2.6, "file")] + badge_play_small())
    I["fem_equation"] = ("Równanie", "inspect",
                         [path("M18 4 H6 L13 12 L6 20 H18", "edge.thick"), line(18, 4, 18, 6.5, "edge.thick"),
                          line(18, 20, 18, 17.5, "edge.thick")])
    I["fem_result"] = ("Wyniki", "inspect",
                       [poly([(2.5, 8), (7.25, 8), (7.25, 16), (2.5, 16)], "res.blue"),
                        poly([(7.25, 8), (12, 8), (12, 16), (7.25, 16)], "res.green"),
                        poly([(12, 8), (16.75, 8), (16.75, 16), (12, 16)], "res.yellow"),
                        poly([(16.75, 8), (21.5, 8), (21.5, 16), (16.75, 16)], "res.red"),
                        path("M2.5 8 H21.5 V16 H2.5 Z", "outline")])
    I["fem_purge"] = ("Usuń wyniki", "inspect",
                      [poly([(2.5, 5), (8, 5), (8, 12), (2.5, 12)], "res.blue"), poly([(8, 5), (13.5, 5), (13.5, 12), (8, 12)], "res.yellow"),
                       poly([(13.5, 5), (19, 5), (19, 12), (13.5, 12)], "res.red"), path("M2.5 5 H19 V12 H2.5 Z", "outline")]
                      + badge_x())
    I["fem_warp"] = ("Deformacja", "inspect",
                     [path("M2.5 9 H21.5 V14 H2.5 Z", "sketch.dash"),
                      path("M2.5 9 Q 12 9, 21.5 16 L21.5 21 Q 12 14, 2.5 14 Z", "res.red"),
                      path("M2.5 9 Q 12 9, 21.5 16 L21.5 21 Q 12 14, 2.5 14 Z", "outline")] + [line(2.5, 6, 2.5, 17, "edge.thick")])
    I["fem_filter"] = ("Filtr wyników", "inspect",
                       [path("M3 4 H21 L14 12.5 V20 L10 17.5 V12.5 Z", "add.flat")])
    I["fem_contours"] = ("Kontury", "inspect",
                         [ellipse(12, 12, 9.5, 7.5, "res.blue"), ellipse(12.8, 12.4, 6.8, 5.2, "res.green"),
                          ellipse(13.4, 12.8, 4.2, 3.2, "res.yellow"), ellipse(13.8, 13, 1.8, 1.4, "res.red"),
                          ellipse(12, 12, 9.5, 7.5, "outline")])
    I["fem_glyph"] = ("Symbole wektorów", "inspect",
                      [arrow(x, y, x + 4, y - 3, "accent", 1.7) for x in (3.5, 10, 16.5) for y in (8, 14, 20)])
    I["fem_plot"] = ("Wykres", "inspect",
                     [pline(pts(3.5, 3, 3.5, 20.5, 21, 20.5), "edge.thick"),
                      pline(pts(5.5, 17, 9, 11, 12.5, 14, 16, 6.5, 20, 9), "accent")])

    # ============================ LOGO DODATKU ===============================
    I["logo"] = ("CadRibbon", "create",
                 [path("M2 2.5 H22 V9.5 H2 Z", "file"), line(2, 6.2, 22, 6.2, "edge.thin")]
                 + [poly([(x, 3.6), (x + 4.4, 3.6), (x + 4.4, 5.2), (x, 5.2)], "accent.fill") for x in (3.4, 9.8, 16.2)]
                 + [poly([(x, 7.1), (x + 2.2, 7.1), (x + 2.2, 8.6), (x, 8.6)], "datum.flat") for x in (3.4, 6.6, 9.8, 13, 16.2)]
                 + box(0, 0, 0, 7, 7, 5.5, "add", (12, 15.6)))
    return I
