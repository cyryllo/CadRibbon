#!/usr/bin/env python3
"""Buduje makietę (canvas) wstążki + zapisuje układ wstążki jako ribbon_layout.json.

Układ (zakładki -> grupy -> komendy FreeCAD) jest jedynym źródłem prawdy:
użyje go też dodatek do FreeCAD.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "canvas")

# --- ikony wgrane do makiety (kolejność = sortowanie ls) -----------------
ICON_ORDER = """addons assembly_new assembly binder body_new body boolean box c_coincident c_dimension c_equal chamfer
check c_horizontal c_lock clone c_parallel c_perpendicular c_symmetric c_tangent customize c_vertical cylinder datum_line
datum_plane datum_point draft file_new file_open fillet groove helix hole image import insert joint_fixed joint_revolute
joint_slider local_cs loft macro_record macro_run measure mirror pad pattern_linear pattern_polar pocket prefs redo revolve
save section shell sk_arc sk_circle sk_construction sketch sk_extend sk_external sk_fillet sk_leave sk_line sk_mirror
sk_offset sk_point sk_polygon sk_polyline sk_rect sk_slot sk_spline sk_trim solve spreadsheet surf_blend surf_boundary
surf_extend surf_fill surf_offset surf_sections sweep transform undo""".split()
ICON_IDS = """ce994737df740c13b7cd9a0ecb10ea50 565158782e8de3ad6c534f26130ba55d 58898dcf8c9ac090d18ca94b9a5f9edb
9a8022390bdbabf774a136a38f1e55cc 7a8912036855ffc97b28136e456b811e 054e90ba90dabdef0a5be6de333008cb
a9e36f6c08f27a323fdc43adf335aa2c 9eafa62e1c1746bdde3fe07315ecfff1 8d36b43080f792cbabb295da75c081ec
88bd3bc7b7006a9a00bdc6f10adcce32 dbbfada423fb082a8caa90d8c34d7a4c 9570620e577a0a90893f2ce70dca1708
161ba5f81b0e1c6db57a0cad44778d8c bc2c4afdbd4c69e3c95e7bbe665ffcb3 9b1ed2ebec5a8574f034a7a803cefbbe
6b99888c88ffc74b61b73ba8c041a565 cf43407cc0d502d7b866603aeed669f1 13e2fa5a0ef1fb56f2e6dfce68003874
8fa45a176c7080a86983670e98f195f5 7fc86f08de1c6a578cec791677e993bb 77d135b13a9589e82ac4de3101f5fd21
aa9e0b3920c33c3b2e627a5042ced3b1 7e1d2c986b3e283991fc6491bf2a56a2 52629e438a4e72af812402f99ae31a29
b93025924c8a48cf5d2bc0c4a14b5f4a
6f0204f80ca3940ee454c6da009d68a7 a574d8b10c18cb69d5590968a4702c9a 73ddd10f7c0ea1f77b79cd1bb3dc5bf3
97fdb02a9164fd28ecf0d4e69c1c4e38 a70c0429434827cc2fbdb7548bb519dc 3b3e9e60bd9fe606c1b9c55d7178eec0
01700b3fd13286b4d7b08c0cf7a3c31b 0000760822c11fd1eb472d3dfb452b78 925b7c86ff8e29e5e650dde19556fa4b
62cf2c387fd0b54e3b9be7e3474c5bd7 209144e7af38b0383040a490d7e44904 4e53aec1ed42d96253de7bef81e9cf94
59f2da86a292314940fc5db38e317e1c fa2d058351ccca2b45b4498478e2c006 5116f11f228411bf5f64be48dbf43847
692a0b08f60fce2d17bc3f1036f57e1a b8ead4c7992f539e304eb90493dcbf4d 569470f0fd039b1cb0a9f6244a9c3848
bff331e9b29524dfa671be954f375406 40b03ee960b50ba84a0aeaf434179daf f377f7908640d35956cda79b62a9e35e
0459473973cb08f57a6ab16e122b9b47 17f9eaee44316e7392e4f4c0096619eb e2cff2e0d91646d97552937af806d759
6c5ba1a423d3a2e5a3fc8ea651ae828e
db50ce17c6f5a089dc492299f1ed2a73 f316992b9d52447bafc8f8cf2db3db11 0e0ba2c68cd6f6e7171e911705008a29
f882bc87cd6a484e4754367c8f6e1788 ec2e29c2b4976737284a2a618bcc1c70 42f65b7ae63e3c043d3b37397408dcca
6d3b593692636a08c444df56428034fd 55f9aff7e3615e9164f9f133be74ded5 429735ff22203e8e5ad1ed10244894da
d673ef7720e7152a05e7a0acc1cd7164 52661bea847473e5a609f68f24b38799 46072a4c0b3cf9fd3a9919fc851edd26
6370cfa1f698d09627a6a440980fb60f 6b00646e741a84d3ce458811f27a2f1a 2647596cd661f42a548c860abc21b824
8f465551c053ce0d5e5653ecd8a6a752 571e4e8f25000765942468c961c5d01a 38a5c6f391a7dfc103998dd93c9d217c
f283607133ece3a7e491c9df7bcd62ff c9e8cd508dd22818d312208ec8dc3dfb e28b1b21019207e25301f445bb7f0d75
b1fb5557b056755239e8854e4d8c3269 6aa8d16a487061aeb4e4df94eb484c38 28c718b562f20263c958830310b1dd00
9a1a0035f76063146a4a07d1eeaa9ac5
f9ce9ec7aaec1066133ec90e8edd78a5 3a1b7a5b53f757c0b74d3a38a3b8a4f6 408f091834085743c2634fdf5630f52e
8dd104923ffca4bac993433fd846c8ec 5c9c06189c4ea6a5732a7c71294c8746 b05485a63e0006f9584b85ed6529fdc9
a66fbecb2b0caced93610c6c047ee4fb 99d6b684867bc1e0f6d12c941b12ef63 dd4b5df365e17086ec1deac8829a0226""".split()
assert len(ICON_ORDER) == len(ICON_IDS) == 84, (len(ICON_ORDER), len(ICON_IDS))
ICON = {n: "/_blob/" + i for n, i in zip(ICON_ORDER, ICON_IDS)}
# ikony dodane później (wgrane osobno)
ICON.update({"component_new": "/_blob/d249930a0eb08f43ba68683ce8592266", "home": "/_blob/21166054f3fd6600e7ae4edfa2c1d4a0"})

# --- komendy: klucz -> (nazwa PL, komenda FreeCAD, ikona) -----------------
CMDS = {
    # bryła / utwórz
    "component":   ("Nowy komponent", "CadRibbon_NewComponent", "component_new"),
    "body":        ("Nowa bryła (Body)", "PartDesign_Body", "body_new"),
    "sketch":      ("Utwórz szkic", "CadRibbon_NewSketch", "sketch"),
    "pad":         ("Wyciągnięcie", "PartDesign_Pad", "pad"),
    "pocket":      ("Wycięcie", "PartDesign_Pocket", "pocket"),
    "revolve":     ("Obrót", "PartDesign_Revolution", "revolve"),
    "groove":      ("Rowek obrotowy", "PartDesign_Groove", "groove"),
    "loft":        ("Przejście (Loft)", "PartDesign_AdditiveLoft", "loft"),
    "sweep":       ("Przeciągnięcie (Sweep)", "PartDesign_AdditivePipe", "sweep"),
    "helix":       ("Spirala", "PartDesign_AdditiveHelix", "helix"),
    "box":         ("Prostopadłościan", "PartDesign_CompPrimitiveAdditive#0", "box"),
    "cylinder":    ("Walec", "PartDesign_CompPrimitiveAdditive#1", "cylinder"),
    "hole":        ("Otwór", "PartDesign_Hole", "hole"),
    "mirror":      ("Lustro", "PartDesign_Mirrored", "mirror"),
    "pat_lin":     ("Szyk liniowy", "PartDesign_LinearPattern", "pattern_linear"),
    "pat_pol":     ("Szyk kołowy", "PartDesign_PolarPattern", "pattern_polar"),
    # bryła / modyfikuj
    "fillet":      ("Zaokrąglenie", "PartDesign_Fillet", "fillet"),
    "chamfer":     ("Fazowanie", "PartDesign_Chamfer", "chamfer"),
    "shell":       ("Skorupa", "PartDesign_Thickness", "shell"),
    "draft":       ("Pochylenie", "PartDesign_Draft", "draft"),
    "boolean":     ("Operacja logiczna", "PartDesign_Boolean", "boolean"),
    "transform":   ("Przesuń / obróć", "Std_TransformManip", "transform"),
    # konstrukcja
    "d_plane":     ("Płaszczyzna pomocnicza", "PartDesign_Plane", "datum_plane"),
    "d_line":      ("Oś pomocnicza", "PartDesign_Line", "datum_line"),
    "d_point":     ("Punkt pomocniczy", "PartDesign_Point", "datum_point"),
    "d_cs":        ("Lokalny układ współrz.", "PartDesign_CoordinateSystem", "local_cs"),
    "binder":      ("Łącznik geometrii", "PartDesign_SubShapeBinder", "binder"),
    # złożenie
    "asm_new":     ("Nowe złożenie", "Assembly_CreateAssembly", "assembly_new"),
    "asm_insert":  ("Wstaw komponent", "Assembly_Insert", "insert"),
    "j_fixed":     ("Złącze stałe", "Assembly_CreateJointFixed", "joint_fixed"),
    "j_rev":       ("Złącze obrotowe", "Assembly_CreateJointRevolute", "joint_revolute"),
    "j_slide":     ("Złącze przesuwne", "Assembly_CreateJointSlider", "joint_slider"),
    "asm_solve":   ("Rozwiąż złożenie", "Assembly_SolveAssembly", "solve"),
    # zbadaj
    "measure":     ("Pomiar", "Std_Measure", "measure"),
    "section":     ("Przekrój", "Part_SectionCut", "section"),
    "checkgeo":    ("Sprawdź geometrię", "Part_CheckGeometry", "check"),
    # wstaw
    "import":      ("Importuj plik", "Std_Import", "import"),
    "image":       ("Obraz referencyjny", "CadRibbon_ImagePlane", "image"),
    "clone":       ("Klon bryły", "PartDesign_Clone", "clone"),
    # szkic / utwórz
    "s_line":      ("Linia", "Sketcher_CreateLine", "sk_line"),
    "s_poly":      ("Polilinia", "Sketcher_CreatePolyline", "sk_polyline"),
    "s_rect":      ("Prostokąt", "Sketcher_CreateRectangle", "sk_rect"),
    "s_circle":    ("Okrąg", "Sketcher_CreateCircle", "sk_circle"),
    "s_arc":       ("Łuk", "Sketcher_CreateArc", "sk_arc"),
    "s_slot":      ("Fasolka (Slot)", "Sketcher_CreateSlot", "sk_slot"),
    "s_polygon":   ("Wielokąt foremny", "Sketcher_CreateHexagon", "sk_polygon"),
    "s_spline":    ("Krzywa B-spline", "Sketcher_CreateBSpline", "sk_spline"),
    "s_point":     ("Punkt", "Sketcher_CreatePoint", "sk_point"),
    "s_ext":       ("Rzutuj geometrię", "Sketcher_Projection", "sk_external"),
    # szkic / modyfikuj
    "s_fillet":    ("Zaokrąglenie szkicu", "Sketcher_CreateFillet", "sk_fillet"),
    "s_trim":      ("Przytnij", "Sketcher_Trimming", "sk_trim"),
    "s_extend":    ("Wydłuż", "Sketcher_Extend", "sk_extend"),
    "s_offset":    ("Odsunięcie", "Sketcher_Offset", "sk_offset"),
    "s_mirror":    ("Odbicie lustrzane", "Sketcher_Symmetry", "sk_mirror"),
    "s_constr":    ("Linia konstrukcyjna", "Sketcher_ToggleConstruction", "sk_construction"),
    # szkic / wiązania
    "c_dim":       ("Wymiar", "Sketcher_Dimension", "c_dimension"),
    "c_coin":      ("Zbieżność", "Sketcher_ConstrainCoincidentUnified", "c_coincident"),
    "c_hor":       ("Poziomo", "Sketcher_ConstrainHorizontal", "c_horizontal"),
    "c_ver":       ("Pionowo", "Sketcher_ConstrainVertical", "c_vertical"),
    "c_par":       ("Równolegle", "Sketcher_ConstrainParallel", "c_parallel"),
    "c_perp":      ("Prostopadle", "Sketcher_ConstrainPerpendicular", "c_perpendicular"),
    "c_tan":       ("Styczność", "Sketcher_ConstrainTangent", "c_tangent"),
    "c_eq":        ("Równość", "Sketcher_ConstrainEqual", "c_equal"),
    "c_sym":       ("Symetria", "Sketcher_ConstrainSymmetric", "c_symmetric"),
    "c_lock":      ("Zablokuj", "Sketcher_ConstrainLock", "c_lock"),
    "s_leave":     ("Zakończ szkic", "Sketcher_LeaveSketch", "sk_leave"),
    # powierzchnia
    "sf_fill":     ("Wypełnienie", "Surface_Filling", "surf_fill"),
    "sf_bound":    ("Powierzchnia z krawędzi", "Surface_GeomFillSurface", "surf_boundary"),
    "sf_sect":     ("Powierzchnia z przekrojów", "Surface_Sections", "surf_sections"),
    "sf_blend":    ("Krzywa przejściowa", "Surface_BlendCurve", "surf_blend"),
    "sf_extend":   ("Wydłuż ścianę", "Surface_ExtendFace", "surf_extend"),
    "sf_offset":   ("Odsunięcie powierzchni", "Part_Offset", "surf_offset"),
    # narzędzia
    "m_run":       ("Uruchom makro", "Std_DlgMacroExecute", "macro_run"),
    "m_rec":       ("Nagraj makro", "Std_DlgMacroRecord", "macro_record"),
    "sheet":       ("Arkusz parametrów", "Spreadsheet_CreateSheet", "spreadsheet"),
    "addons":      ("Menedżer dodatków", "Std_AddonMgr", "addons"),
    "customize":   ("Dostosuj", "Std_DlgCustomize", "customize"),
    "prefs":       ("Preferencje", "Std_DlgPreferences", "prefs"),
}

TABS = [
    {"id": "solid", "label": "BRYŁA", "note": "Modelowanie brył (PartDesign) z narzędziami złożenia i pomiaru", "groups": [
        {"label": "UTWÓRZ", "primary": ["component", "sketch", "pad", "pocket", "revolve", "hole"],
         "items": ["component", "body", "sketch", "pad", "pocket", "revolve", "groove", "loft", "sweep", "helix", "box", "cylinder", "hole", "mirror", "pat_lin", "pat_pol"]},
        {"label": "MODYFIKUJ", "primary": ["fillet", "chamfer", "shell", "draft", "boolean"],
         "items": ["fillet", "chamfer", "shell", "draft", "boolean", "transform"]},
        {"label": "KONSTRUKCJA", "primary": ["d_plane", "d_line"],
         "items": ["d_plane", "d_line", "d_point", "d_cs", "binder"]},
        {"label": "ZŁÓŻ", "primary": ["asm_new", "asm_insert", "j_fixed"],
         "items": ["asm_new", "asm_insert", "j_fixed", "j_rev", "j_slide", "asm_solve"]},
        {"label": "ZBADAJ", "primary": ["measure", "section"],
         "items": ["measure", "section", "checkgeo"]},
        {"label": "WSTAW", "primary": ["import", "image"],
         "items": ["import", "image", "clone"]},
    ]},
    {"id": "sketch", "label": "SZKIC", "note": "Zakładka szkicu: pojawia się w trakcie edycji szkicu (Sketcher)", "groups": [
        {"label": "UTWÓRZ", "primary": ["s_line", "s_rect", "s_circle", "s_arc", "s_slot"],
         "items": ["s_line", "s_poly", "s_rect", "s_circle", "s_arc", "s_slot", "s_polygon", "s_spline", "s_point", "s_ext"]},
        {"label": "MODYFIKUJ", "primary": ["s_fillet", "s_trim", "s_offset"],
         "items": ["s_fillet", "s_trim", "s_extend", "s_offset", "s_mirror", "s_constr"]},
        {"label": "WIĄZANIA", "primary": ["c_dim", "c_coin", "c_hor", "c_ver", "c_tan", "c_eq"],
         "items": ["c_dim", "c_coin", "c_hor", "c_ver", "c_par", "c_perp", "c_tan", "c_eq", "c_sym", "c_lock"]},
        {"label": "ZAKOŃCZ", "primary": ["s_leave"], "items": ["s_leave"]},
    ]},
    {"id": "surface", "label": "POWIERZCHNIA", "note": "Powierzchnie (Surface + Part)", "groups": [
        {"label": "UTWÓRZ", "primary": ["sf_fill", "sf_bound", "sf_sect"],
         "items": ["sf_fill", "sf_bound", "sf_sect", "sf_blend"]},
        {"label": "MODYFIKUJ", "primary": ["sf_extend", "sf_offset"], "items": ["sf_extend", "sf_offset"]},
        {"label": "ZBADAJ", "primary": ["measure", "checkgeo"], "items": ["measure", "section", "checkgeo"]},
    ]},
    {"id": "tools", "label": "NARZĘDZIA", "note": "Makra, parametry i ustawienia", "groups": [
        {"label": "MAKRA", "primary": ["m_run", "m_rec"], "items": ["m_run", "m_rec"]},
        {"label": "PARAMETRY", "primary": ["sheet"], "items": ["sheet"]},
        {"label": "USTAWIENIA", "primary": ["addons", "customize", "prefs"], "items": ["addons", "customize", "prefs"]},
    ]},
]

for t in TABS:
    for g in t["groups"]:
        for k in g["primary"] + g["items"]:
            assert k in CMDS, k
            assert CMDS[k][2] in ICON, CMDS[k][2]

CMDS_JS = json.dumps({k: [v[0], v[1], ICON[v[2]]] for k, v in CMDS.items()}, ensure_ascii=False)
TABS_JS = json.dumps(TABS, ensure_ascii=False)

def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;")

HEAD = """<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&amp;family=JetBrains+Mono:wght@400;500&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0}}
{css}
</style>
</helmet>
"""

MAIN_CSS = """button{font-family:Inter,system-ui,sans-serif}
.tab{height:36px;padding:0 18px;border:0;border-bottom:2px solid transparent;background:none;font-weight:600;font-size:12px;letter-spacing:.07em;color:#4a5663;cursor:pointer}
.tab:hover{color:#1d2733;background:#f1f4f8}
.tab.on{color:#1f6fd1;border-bottom-color:#1f6fd1}
.cmd{min-width:44px;min-height:46px;padding:4px;border:1px solid transparent;border-radius:6px;background:none;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;cursor:pointer;font-weight:500;font-size:10.5px;line-height:1.15;color:#2b3644}
.cmd:hover{background:#eef3f9;border-color:#d3dfec}
.grp{border:0;background:none;padding:4px 8px;border-radius:4px;font-weight:600;font-size:10.5px;letter-spacing:.08em;color:#3b4754;cursor:pointer;display:flex;gap:4px;align-items:center}
.grp:hover,.grp.on{background:#e4edf8;color:#123c70}
.mi{width:100%;display:flex;align-items:center;gap:10px;padding:6px 8px;border:0;border-radius:6px;background:none;cursor:pointer;text-align:left;font-weight:500;font-size:13px;color:#1d2733}
.mi:hover{background:#eef3f9}
.ib{width:34px;height:34px;border:0;border-radius:6px;background:none;display:flex;align-items:center;justify-content:center;cursor:pointer}
.ib:hover{background:#eef1f5}
.nv{border:0;background:none;padding:6px 10px;border-radius:6px;font-size:12px;font-weight:500;color:#2b3644;cursor:pointer}
.nv:hover{background:#eef1f5}"""

CHEV = '<svg width="10" height="10" viewBox="0 0 10 10" aria-hidden="true"><path d="M2 3.5 L5 6.5 L8 3.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"></path></svg>'

def tree_row(depth, icon, label, sel=False, chev=False):
    bg = "background: #e4edf8; color: #123c70; font-weight: 600;" if sel else ""
    c = '<span style="width: 12px; color: #6b7785; font-size: 10px">▾</span>' if chev else '<span style="width: 12px"></span>'
    img = f'<img src="{ICON[icon]}" alt="" style="width: 18px; height: 18px">' if icon else ""
    return (f'<div style="display: flex; align-items: center; gap: 6px; height: 28px; padding-left: {8 + depth * 16}px; '
            f'border-radius: 4px; font-size: 13px; {bg}">{c}{img}<span>{label}</span></div>\n')

PART_SVG = """<svg width="560" height="420" viewBox="0 0 400 300" role="img" aria-label="Model wspornika w widoku izometrycznym">
<g transform="translate(0,22)" stroke="#44515f" stroke-width="1.3" stroke-linejoin="round">
<polygon points="60,170 200,240 200,262 60,192" fill="#c9d2dc"></polygon>
<polygon points="200,240 340,170 340,192 200,262" fill="#aeb9c5"></polygon>
<polygon points="60,170 200,100 340,170 200,240" fill="#e3e8ee"></polygon>
<ellipse cx="250" cy="198" rx="17" ry="9.5" fill="#56626f"></ellipse>
<ellipse cx="292" cy="170" rx="17" ry="9.5" fill="#56626f"></ellipse>
<polygon points="60,170 82,181 82,71 60,60" fill="#c9d2dc"></polygon>
<polygon points="82,181 222,111 222,1 82,71" fill="#b7c2ce"></polygon>
<polygon points="60,60 200,-10 222,1 82,71" fill="#e3e8ee"></polygon>
<ellipse cx="152" cy="80" rx="13" ry="20" fill="#56626f" transform="rotate(-27 152 80)"></ellipse>
<line x1="82" y1="181" x2="222" y2="111" stroke="#1f6fd1" stroke-width="4" stroke-linecap="round"></line>
</g>
</svg>"""

CUBE_SVG = """<svg width="92" height="92" viewBox="0 0 92 92" role="img" aria-label="Kostka widoku">
<g stroke="#7d8a98" stroke-width="1" stroke-linejoin="round">
<polygon points="46,8 82,26 46,44 10,26" fill="#f7f9fb"></polygon>
<polygon points="10,26 46,44 46,84 10,66" fill="#e6ebf0"></polygon>
<polygon points="46,44 82,26 82,66 46,84" fill="#d7dee6"></polygon>
</g>
<g font-family="Inter, sans-serif" font-size="9" font-weight="600" fill="#3b4754" text-anchor="middle">
<text x="46" y="29">GÓRA</text><text x="28" y="59">PRZÓD</text><text x="64" y="59">PRAWO</text>
</g>
</svg>"""

TRIAD_SVG = """<svg width="70" height="70" viewBox="0 0 70 70" role="img" aria-label="Osie X Y Z">
<g stroke-width="2" stroke-linecap="round">
<line x1="20" y1="50" x2="56" y2="50" stroke="#d14343"></line>
<line x1="20" y1="50" x2="38" y2="36" stroke="#2e9e5b"></line>
<line x1="20" y1="50" x2="20" y2="12" stroke="#1f6fd1"></line>
</g>
<g font-family="Inter, sans-serif" font-size="10" font-weight="700">
<text x="59" y="54" fill="#d14343">X</text><text x="40" y="34" fill="#2e9e5b">Y</text><text x="16" y="10" fill="#1f6fd1">Z</text>
</g>
</svg>"""

def ib(icon, label):
    return f'<button class="ib" title="{label}" aria-label="{label}"><img src="{ICON[icon]}" alt="" style="width: 20px; height: 20px"></button>'

MAIN_BODY = f"""<div style="width: 100%; height: 900px; display: flex; flex-direction: column; position: relative; overflow: hidden; background: #f4f6f9; color: #1d2733; font-family: Inter, system-ui, sans-serif">

<sc-if value="{{{{anyOpen}}}}" hint-placeholder-val="{{{{ false }}}}">
<button aria-label="Zamknij menu" onClick="{{{{closeAll}}}}" style="position: absolute; inset: 0; z-index: 10; background: transparent; border: 0; cursor: default"></button>
</sc-if>

<header style="height: 46px; flex-shrink: 0; display: flex; align-items: center; gap: 6px; padding: 0 12px; background: #ffffff; border-bottom: 1px solid #dde3ea; flex-wrap: wrap">
<div style="display: flex; align-items: center; gap: 10px; padding-right: 10px">
<div style="width: 26px; height: 26px; border-radius: 6px; background: #1f6fd1; color: #ffffff; font-weight: 700; font-size: 14px; display: flex; align-items: center; justify-content: center">F</div>
<div style="font-weight: 600; font-size: 14px">FreeCAD</div>
<div style="font-size: 13px; color: #5b6774">wspornik.FCStd</div>
</div>
<div style="width: 1px; height: 22px; background: #dde3ea"></div>
{ib("file_new", "Nowy")}{ib("file_open", "Otwórz")}{ib("save", "Zapisz")}
<div style="width: 1px; height: 22px; background: #dde3ea"></div>
{ib("undo", "Cofnij")}{ib("redo", "Ponów")}
<div style="flex: 1"></div>
<label style="display: flex; align-items: center; gap: 8px; height: 30px; width: 260px; padding: 0 10px; border: 1px solid #d5dce4; border-radius: 8px; background: #f7f9fb; font-size: 13px; color: #5b6774">
<svg width="14" height="14" viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="#5b6774" stroke-width="2"></circle><line x1="15.5" y1="15.5" x2="21" y2="21" stroke="#5b6774" stroke-width="2" stroke-linecap="round"></line></svg>
<input placeholder="Szukaj komendy…" aria-label="Szukaj komendy" style="border: 0; background: transparent; outline: none; font: inherit; color: #1d2733; width: 100%">
<span style="font-family: 'JetBrains Mono', monospace; font-size: 11px; color: #5b6774; border: 1px solid #d5dce4; border-radius: 4px; padding: 1px 5px">S</span>
</label>
</header>

<nav aria-label="Zakładki" style="height: 37px; flex-shrink: 0; display: flex; align-items: flex-end; padding: 0 8px; background: #ffffff; border-bottom: 1px solid #e3e8ee; flex-wrap: wrap">
<sc-for list="{{{{tabs}}}}" as="t" hint-placeholder-count="4">
<button class="{{{{t.cls}}}}" onClick="{{{{t.pick}}}}">{{{{t.label}}}}</button>
</sc-for>
</nav>

<div style="flex-shrink: 0; display: flex; flex-wrap: wrap; align-items: stretch; padding: 6px 8px 4px; background: #ffffff; border-bottom: 1px solid #dde3ea; box-shadow: 0 1px 3px rgba(20, 30, 45, 0.06); position: relative; z-index: 5">
<sc-for list="{{{{groups}}}}" as="g" hint-placeholder-count="6">
<div style="position: relative; display: flex; flex-direction: column; align-items: center; justify-content: space-between; gap: 2px; padding: 0 10px; border-right: 1px solid #e3e8ee">
<div style="display: flex; gap: 2px; align-items: flex-start">
<sc-for list="{{{{g.primary}}}}" as="c" hint-placeholder-count="4">
<button class="cmd" title="{{{{c.tip}}}}" aria-label="{{{{c.name}}}}" onClick="{{{{c.run}}}}">
<img src="{{{{c.icon}}}}" alt="" style="width: 30px; height: 30px">
<sc-if value="{{{{showLabels}}}}" hint-placeholder-val="{{{{ false }}}}"><span style="max-width: 62px; text-align: center">{{{{c.name}}}}</span></sc-if>
</button>
</sc-for>
</div>
<button class="{{{{g.cls}}}}" aria-expanded="{{{{g.open}}}}" onClick="{{{{g.toggle}}}}">{{{{g.label}}}} {CHEV}</button>
<sc-if value="{{{{g.open}}}}" hint-placeholder-val="{{{{ false }}}}">
<div role="menu" style="position: absolute; top: calc(100% + 4px); left: 4px; z-index: 20; width: 340px; max-height: 560px; overflow-y: auto; background: #ffffff; border: 1px solid #d5dce4; border-radius: 10px; box-shadow: 0 10px 28px rgba(20, 30, 45, 0.18); padding: 6px">
<div style="padding: 6px 8px 8px; font-size: 11px; font-weight: 600; letter-spacing: 0.08em; color: #5b6774">{{{{g.label}}}}</div>
<sc-for list="{{{{g.items}}}}" as="it" hint-placeholder-count="6">
<button class="mi" role="menuitem" onClick="{{{{it.run}}}}">
<img src="{{{{it.icon}}}}" alt="" style="width: 22px; height: 22px; flex-shrink: 0">
<span style="flex: 1">{{{{it.name}}}}</span>
<sc-if value="{{{{showIds}}}}" hint-placeholder-val="{{{{ true }}}}"><span style="font-family: 'JetBrains Mono', monospace; font-size: 10.5px; color: #5b6774">{{{{it.id}}}}</span></sc-if>
</button>
</sc-for>
</div>
</sc-if>
</div>
</sc-for>
</div>

<div style="flex: 1; min-height: 0; display: flex">
<aside style="width: 260px; flex-shrink: 0; display: flex; flex-direction: column; background: #ffffff; border-right: 1px solid #dde3ea; padding: 10px 8px; gap: 4px; overflow: hidden">
<div style="padding: 2px 8px 6px; font-size: 11px; font-weight: 600; letter-spacing: 0.08em; color: #5b6774">PRZEGLĄDARKA</div>
{tree_row(0, None, "wspornik", chev=True)}{tree_row(1, "body", "Body", chev=True)}{tree_row(2, "local_cs", "Origin")}{tree_row(2, "sketch", "Szkic")}{tree_row(2, "pad", "Wyciągnięcie")}{tree_row(2, "sketch", "Szkic001")}{tree_row(2, "pad", "Wyciągnięcie001")}{tree_row(2, "hole", "Otwór")}{tree_row(2, "fillet", "Zaokrąglenie", sel=True)}
<div style="margin-top: 14px; padding: 10px 8px 6px; border-top: 1px solid #e3e8ee; font-size: 11px; font-weight: 600; letter-spacing: 0.08em; color: #5b6774">WŁAŚCIWOŚCI</div>
<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 6px 8px; padding: 0 8px; font-size: 12.5px">
<span style="color: #5b6774">Promień</span><span>2,00 mm</span>
<span style="color: #5b6774">Krawędzie</span><span>1</span>
<span style="color: #5b6774">Wszystkie krawędzie</span><span>Nie</span>
<span style="color: #5b6774">Odśwież</span><span>Tak</span>
</div>
</aside>

<main style="flex: 1; min-width: 0; position: relative; background: #e8ecf1; display: flex; align-items: center; justify-content: center">
{PART_SVG}
<div style="position: absolute; top: 16px; right: 18px">{CUBE_SVG}</div>
<div style="position: absolute; bottom: 14px; left: 16px">{TRIAD_SVG}</div>
<div style="position: absolute; bottom: 18px; left: 50%; transform: translateX(-50%); display: flex; gap: 2px; padding: 4px; background: #ffffff; border: 1px solid #d5dce4; border-radius: 10px; box-shadow: 0 2px 8px rgba(20, 30, 45, 0.08)">
<button class="nv">Dopasuj</button><button class="nv">Izometria</button><button class="nv">Przód</button><button class="nv">Góra</button><button class="nv">Cieniowanie ▾</button>
</div>
</main>
</div>

<footer style="height: 30px; flex-shrink: 0; display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 0 14px; background: #ffffff; border-top: 1px solid #dde3ea; font-size: 12px; color: #3b4754; flex-wrap: wrap">
<div style="display: flex; align-items: center; gap: 8px">
<span style="width: 8px; height: 8px; border-radius: 4px; background: #2e9e5b"></span>
<span>{{{{status}}}}</span>
<span style="font-family: 'JetBrains Mono', monospace; font-size: 11.5px; color: #1f6fd1">{{{{statusId}}}}</span>
</div>
<div style="color: #5b6774">Nawigacja: Gesture · mm</div>
</footer>
</div>
</x-dc>
"""

MAIN_SCRIPT = """<script type="text/x-dc" data-dc-script data-props='{"showLabels":{"editor":"boolean","default":false,"section":"Wstążka"},"showIds":{"editor":"boolean","default":true,"section":"Wstążka"},"$preview":{"width":1440,"height":900}}'>
const CMDS = __CMDS__;
const TABS = __TABS__;
class Component extends DCLogic {
cmd(k) {
const c = CMDS[k];
return { key: k, name: c[0], id: c[1], icon: c[2], tip: c[0] + ' (' + c[1] + ')', run: () => this.setState({ last: k, open: null }) };
}
renderVals() {
const s = this.state || {};
const tabId = s.tab || 'solid';
const open = s.open || null;
const tabs = TABS.map((t) => ({ label: t.label, cls: t.id === tabId ? 'tab on' : 'tab', pick: () => this.setState({ tab: t.id, open: null }) }));
const cur = TABS.find((t) => t.id === tabId) || TABS[0];
const groups = cur.groups.map((g, i) => {
const gid = tabId + ':' + i;
const isOpen = open === gid;
return {
label: g.label, open: isOpen, cls: isOpen ? 'grp on' : 'grp',
toggle: () => this.setState({ open: isOpen ? null : gid }),
primary: g.primary.map((k) => this.cmd(k)),
items: g.items.map((k) => this.cmd(k)),
};
});
const last = s.last ? CMDS[s.last] : null;
return {
tabs, groups,
anyOpen: !!open,
closeAll: () => this.setState({ open: null }),
showLabels: this.props.showLabels ?? false,
showIds: this.props.showIds ?? true,
status: last ? 'Uruchomiono: ' + last[0] : 'Gotowe. Kliknij ikonę lub nazwę grupy, aby rozwinąć listę.',
statusId: last ? last[1] : '',
};
}
}
</script>
</body>
</html>
"""

MAP_CSS = """h2{margin:0}"""

MAP_BODY = """<div style="width: 100%; min-height: 2100px; box-sizing: border-box; background: #f4f6f9; color: #1d2733; font-family: Inter, system-ui, sans-serif; padding: 48px 32px">
<div style="max-width: 1280px; margin: 0 auto; display: flex; flex-direction: column; gap: 40px">
<div style="display: flex; flex-direction: column; gap: 10px; max-width: 820px">
<div style="font-size: 12px; font-weight: 600; letter-spacing: 0.08em; color: #1f6fd1">MAPA KOMEND</div>
<h1 style="margin: 0; font-size: 34px; line-height: 1.15; font-weight: 700">Co kryje się pod każdym przyciskiem wstążki</h1>
<p style="margin: 0; font-size: 15px; line-height: 1.55; color: #3b4754">Każda pozycja wywołuje istniejącą komendę FreeCAD, więc wstążka nie wymaga przepisywania funkcji, a jedynie ich nowego ułożenia. Pogrubione pozycje są widoczne od razu na wstążce, pozostałe kryją się w rozwijanej liście grupy. Identyfikatory sprawdzone na FreeCAD 26.3; CadRibbon_ImagePlane to komenda dodatku.</p>
</div>
<sc-for list="{{tabs}}" as="t" hint-placeholder-count="4">
<section style="display: flex; flex-direction: column; gap: 16px">
<div style="display: flex; align-items: baseline; gap: 14px; flex-wrap: wrap">
<h2 style="font-size: 22px; font-weight: 700; letter-spacing: 0.04em">{{t.label}}</h2>
<span style="font-size: 14px; color: #5b6774">{{t.note}}</span>
</div>
<div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 16px; align-items: start">
<sc-for list="{{t.groups}}" as="g" hint-placeholder-count="4">
<div style="background: #ffffff; border: 1px solid #dde3ea; border-radius: 10px; padding: 12px 12px 8px; display: flex; flex-direction: column; gap: 2px">
<div style="font-size: 11px; font-weight: 600; letter-spacing: 0.08em; color: #5b6774; padding: 0 4px 8px">{{g.label}}</div>
<sc-for list="{{g.items}}" as="it" hint-placeholder-count="5">
<div style="display: flex; align-items: center; gap: 10px; min-height: 32px; padding: 0 4px">
<img src="{{it.icon}}" alt="" style="width: 24px; height: 24px; flex-shrink: 0">
<span style="flex: 1; font-size: 13px; font-weight: {{it.weight}}">{{it.name}}</span>
<span style="font-family: 'JetBrains Mono', monospace; font-size: 10.5px; color: #5b6774">{{it.id}}</span>
</div>
</sc-for>
</div>
</sc-for>
</div>
</section>
</sc-for>
</div>
</div>
</x-dc>
"""

MAP_SCRIPT = """<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":1440,"height":2100}}'>
const CMDS = __CMDS__;
const TABS = __TABS__;
class Component extends DCLogic {
renderVals() {
const tabs = TABS.map((t) => ({
label: t.label, note: t.note,
groups: t.groups.map((g) => ({
label: g.label,
items: g.items.map((k) => ({ name: CMDS[k][0], id: CMDS[k][1], icon: CMDS[k][2], weight: g.primary.indexOf(k) >= 0 ? 600 : 400 })),
})),
}));
return { tabs };
}
}
</script>
</body>
</html>
"""

def fill(script):
    return script.replace("__CMDS__", CMDS_JS).replace("__TABS__", TABS_JS)

def main():
    proj = os.path.join(ROOT, "project")
    os.makedirs(proj, exist_ok=True)
    main_html = HEAD.format(title="Wstążka FreeCAD", css=MAIN_CSS) + MAIN_BODY + fill(MAIN_SCRIPT)
    map_html = HEAD.format(title="Mapa komend wstążki", css=MAP_CSS) + MAP_BODY + fill(MAP_SCRIPT)
    with open(os.path.join(proj, "Main.dc.html"), "w") as f:
        f.write(main_html)
    with open(os.path.join(proj, "Mapa.dc.html"), "w") as f:
        f.write(map_html)
    canvas = {
        "v": 3,
        "createdOnFiles": {"v": 1, "at": "2026-12-09T19:30:00Z"},
        "title": "FreeCAD – wstążka w stylu Fusion 360 (makieta)",
        "launch": {"view": "canvas"},
        "pages": [],
        "boards": {
            "Main.dc.html": {"x": 0, "y": 0, "w": 1440, "h": 900, "title": "Wstążka – ekran główny", "expand": "fill", "is_interactive": True},
            "Mapa.dc.html": {"x": 1520, "y": 0, "w": 1440, "h": 2100, "title": "Mapa komend i ikon", "expand": "fill"},
        },
        "order": ["Main.dc.html", "Mapa.dc.html"],
        "notes": {},
        "designSystems": [],
    }
    with open(os.path.join(proj, "canvas.json"), "w") as f:
        json.dump(canvas, f, ensure_ascii=False, indent=1)
    # układ dla przyszłego dodatku
    layout = {"commands": {k: {"label": v[0], "command": v[1], "icon": v[2] + ".svg"} for k, v in CMDS.items()}, "tabs": TABS}
    with open(os.path.join(HERE, "..", "CadRibbon", "ribbon_layout.json"), "w") as f:
        json.dump(layout, f, ensure_ascii=False, indent=1)
    print("Main:", len(main_html), "Mapa:", len(map_html))

if __name__ == "__main__":
    main()
