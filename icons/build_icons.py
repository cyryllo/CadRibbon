#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
"""Buduje ikony dodatku (styl B „Bryła 3D”, motyw jasny i ciemny) oraz mapę ikon
dla zakładek CAM i złożeń.

    python3 icons/build_icons.py   ->  freecad/CadRibbon/icons/{light,dark}/*.svg
                                       freecad/CadRibbon/workbench_icons.json
"""
import json
import os
import shutil

import iconkit as K

STYLE = "B"
HERE = os.path.dirname(os.path.abspath(__file__))
ADDON = os.path.join(HERE, "..", "freecad", "CadRibbon")

# komenda FreeCAD (albo „komenda#wariant”) -> ikona; używane na zakładkach workbenchy
WORKBENCH_ICONS = {
    # CAM
    "CAM_Job": "cam_job", "CAM_Workplane": "cam_workplane", "CAM_Sanity": "cam_sanity",
    "CAM_PostTools#0": "cam_post", "CAM_PostTools#1": "cam_post_selected",
    "CAM_SimTools#0": "cam_simulate", "CAM_SimTools#1": "cam_simulate_legacy",
    "CAM_Inspect": "cam_inspect", "CAM_SelectLoop": "cam_select_loop", "CAM_OpActiveToggle": "cam_op_toggle",
    "CAM_ToolBitDock": "cam_toolbit", "CAM_Profile": "cam_profile", "CAM_Pocket_Shape": "cam_pocket",
    "CAM_MillFacing": "cam_facing", "CAM_Helix": "cam_helix", "CAM_Adaptive": "cam_adaptive", "CAM_Slot": "cam_slot",
    "CAM_DrillingTools#0": "cam_drill", "CAM_DrillingTools#1": "cam_thread",
    "CAM_EngraveTools#0": "cam_engrave", "CAM_EngraveTools#1": "cam_deburr", "CAM_EngraveTools#2": "cam_vcarve",
    "CAM_Pocket3D": "cam_pocket3d", "CAM_OperationCopy": "cam_op_copy", "CAM_Array": "cam_array",
    "CAM_SimpleCopy": "cam_simple_copy", "CAM_DressupTools": "cam_dressup",
    # złożenia
    "Assembly_CreateAssembly": "assembly_new", "Assembly_Insert": "insert", "Assembly_InsertLink": "insert",
    "Assembly_SolveAssembly": "solve", "Assembly_CreateView": "asm_explode", "Assembly_ExplodedView": "asm_explode",
    "Assembly_CreateSnapshot": "asm_snapshot", "Assembly_CreateSimulation": "asm_simulation",
    "Assembly_CreateBom": "asm_bom", "Assembly_ToggleGrounded": "asm_ground",
    "Assembly_CreateJointRigidGroup": "joint_rigid_group", "Assembly_CreateJointFixed": "joint_fixed",
    "Assembly_CreateJointRevolute": "joint_revolute", "Assembly_CreateJointCylindrical": "joint_cylindrical",
    "Assembly_CreateJointSlider": "joint_slider", "Assembly_CreateJointBall": "joint_ball",
    "Assembly_CreateJointDistance": "joint_distance", "Assembly_CreateJointParallel": "joint_parallel",
    "Assembly_CreateJointPerpendicular": "joint_perpendicular", "Assembly_CreateJointAngle": "joint_angle",
    "Assembly_CreateJointRackPinion": "joint_rack_pinion", "Assembly_CreateJointScrew": "joint_screw",
    "Assembly_CreateJointGears": "joint_gears", "Assembly_CreateJointBelt": "joint_belt",
    "Assembly_CreateJointGearBelt#0": "joint_gears", "Assembly_CreateJointGearBelt#1": "joint_belt",
    "Assembly_CreateJointPulleys": "joint_belt", "Part_LinkArrays": "pattern_linear",
}


def variants(name, *icons):
    """Komenda grupowa: wariant i -> ikona (pierwsza ikona także dla samej nazwy)."""
    return {"%s#%d" % (name, i): icon for i, icon in enumerate(icons)}


# TechDraw
WORKBENCH_ICONS.update({
    "TechDraw_PageDefault": "td_page", "TechDraw_PageTemplate": "td_template", "TechDraw_FillTemplateFields": "td_template",
    "TechDraw_RedrawPage": "td_redraw", "TechDraw_PrintAll": "td_print", "TechDraw_View": "td_view",
    "TechDraw_BrokenView": "td_broken", "TechDraw_ActiveView": "td_view", "TechDraw_DetailView": "td_detail",
    "TechDraw_DraftView": "td_view", "TechDraw_SpreadsheetView": "spreadsheet", "TechDraw_ClipGroup": "td_detail",
    "TechDraw_Balloon": "td_balloon", "TechDraw_AxoLengthDimension": "c_dimension", "TechDraw_DimensionRepair": "c_dimension",
    "TechDraw_ExtensionSelectLineAttributes": "td_line_style", "TechDraw_ExtensionChangeLineAttributes": "td_line_style",
    "TechDraw_ExtensionLockUnlockView": "c_lock", "TechDraw_ExtensionPositionSectionView": "td_section",
    "TechDraw_ExtensionCustomizeFormat": "prefs", "TechDraw_ExportPageSVG": "td_export", "TechDraw_ExportPageDXF": "td_export",
    "TechDraw_ToggleFrame": "td_frame", "TechDraw_Hatch": "td_hatch", "TechDraw_GeometricHatch": "td_hatch",
    "TechDraw_RichTextAnnotation": "td_text", "TechDraw_LeaderLine": "td_leader",
    "TechDraw_2PointCosmeticLine": "td_cosmetic_line", "TechDraw_DecorateLine": "td_line_style",
    "TechDraw_ShowAll": "td_line_style", "TechDraw_WeldSymbol": "td_weld", "TechDraw_SurfaceFinishSymbols": "td_finish",
    "TechDraw_HoleShaftFit": "td_fit",
})
WORKBENCH_ICONS.update(variants("TechDraw_SectionGroup", "td_section", "td_section"))
WORKBENCH_ICONS.update(variants("TechDraw_StackGroup", *["td_stack"] * 4))
WORKBENCH_ICONS.update(variants("TechDraw_CompDimensionTools", "c_dimension", "c_dimension", "c_dimension", "c_dimension",
                                "td_dim_radius", "td_dim_diameter", "td_dim_angle", "td_dim_angle", "td_hatch",
                                *["c_dimension"] * 11))
WORKBENCH_ICONS.update(variants("TechDraw_ExtensionExtendShortenLineGroup", "sk_extend", "sk_trim"))
WORKBENCH_ICONS.update(variants("TechDraw_ExtensionCircleCenterLinesGroup", "td_centerline", "td_centerline"))
WORKBENCH_ICONS.update(variants("TechDraw_ExtensionThreadsGroup", *["td_thread"] * 4))
WORKBENCH_ICONS.update(variants("TechDraw_CommandVertexCreationGroup", "td_vertex", "td_vertex"))
WORKBENCH_ICONS.update(variants("TechDraw_ExtensionDrawCirclesGroup", "sk_circle", "sk_circle", "sk_circle", "sk_arc"))
WORKBENCH_ICONS.update(variants("TechDraw_ExtensionLinePPGroup", "c_parallel", "c_perpendicular"))
WORKBENCH_ICONS.update(variants("TechDraw_ExtensionInsertPrefixGroup", *["td_dim_diameter"] * 4))
WORKBENCH_ICONS.update(variants("TechDraw_ExtensionIncreaseDecreaseGroup", "c_dimension", "c_dimension"))
WORKBENCH_ICONS.update(variants("TechDraw_CosmeticVertexGroup", *["td_vertex"] * 3))
WORKBENCH_ICONS.update(variants("TechDraw_CenterLineGroup", *["td_centerline"] * 3))

# Draft
WORKBENCH_ICONS.update({
    "Draft_Line": "sk_line", "Draft_Wire": "sk_polyline", "Draft_Fillet": "sk_fillet", "Draft_Circle": "sk_circle",
    "Draft_Ellipse": "dr_ellipse", "Draft_Rectangle": "sk_rect", "Draft_Polygon": "sk_polygon", "Draft_BSpline": "sk_spline",
    "Draft_Point": "sk_point", "Draft_Facebinder": "binder", "Draft_ShapeString": "dr_shapestring", "Draft_Hatch": "td_hatch",
    "Draft_Text": "dr_text", "Draft_Dimension": "c_dimension", "Draft_Label": "dr_label", "Draft_AnnotationStyleEditor": "prefs",
    "Draft_Move": "dr_move", "Draft_Rotate": "dr_rotate", "Draft_Scale": "dr_scale", "Draft_Mirror": "sk_mirror",
    "Draft_Offset": "sk_offset", "Draft_Trimex": "sk_trim", "Draft_Stretch": "dr_stretch", "Draft_Clone": "clone",
    "Draft_Edit": "dr_edit", "Draft_SubelementHighlight": "dr_edit", "Draft_Join": "dr_join", "Draft_Split": "dr_split",
    "Draft_Upgrade": "dr_upgrade", "Draft_Downgrade": "dr_downgrade", "Draft_WireToBSpline": "sk_spline",
    "Draft_Draft2Sketch": "sketch", "Draft_Slope": "sk_line", "Draft_FlipDimension": "c_dimension",
    "Draft_LayerManager": "dr_layers", "Draft_AddNamedGroup": "dr_group", "Draft_SelectGroup": "dr_group",
    "Draft_AddToLayer": "dr_layers", "Draft_AddToGroup": "dr_group", "Draft_AddConstruction": "sk_construction",
    "Draft_ToggleDisplayMode": "dr_wireframe", "Draft_WorkingPlaneProxy": "datum_plane",
    "Draft_Snap_Lock": "dr_snap", "Draft_Snap_Endpoint": "dr_snap_end", "Draft_Snap_Midpoint": "dr_snap_mid",
    "Draft_Snap_Center": "dr_snap_center", "Draft_Snap_Angle": "td_dim_angle",
    "Draft_Snap_Intersection": "dr_snap_intersection", "Draft_Snap_Perpendicular": "dr_snap_perp",
    "Draft_Snap_Extension": "sk_extend", "Draft_Snap_Parallel": "c_parallel", "Draft_Snap_Special": "dr_snap",
    "Draft_Snap_Near": "dr_snap", "Draft_Snap_Ortho": "dr_snap_perp", "Draft_Snap_Grid": "dr_grid",
    "Draft_Snap_WorkingPlane": "datum_plane", "Draft_Snap_Dimensions": "c_dimension", "Draft_ToggleGrid": "dr_grid",
})
WORKBENCH_ICONS.update(variants("Draft_ArcTools", "sk_arc", "sk_arc"))
WORKBENCH_ICONS.update(variants("Draft_BezierTools", "dr_bezier", "dr_bezier"))
WORKBENCH_ICONS.update(variants("Draft_ArrayTools", "pattern_linear", "pattern_polar", "pattern_polar",
                                *["pattern_linear"] * 6))
WORKBENCH_ICONS.update(variants("Draft_Shape2DViewTools", "dr_2dview", "dr_2dview"))

# FEM
WORKBENCH_ICONS.update({
    "FEM_Analysis": "fem_analysis", "FEM_MaterialSolid": "fem_material", "FEM_MaterialFluid": "fem_fluid",
    "FEM_MaterialMechanicalNonlinear": "fem_plot", "FEM_MaterialReinforced": "fem_reinforced",
    "FEM_MaterialEditor": "prefs", "FEM_ElementGeometry1D": "fem_beam", "FEM_ElementRotation1D": "fem_beam",
    "FEM_ElementGeometry2D": "shell", "FEM_ElementFluid1D": "fem_fluid",
    "FEM_ConstraintInitialFlowVelocity": "fem_flow", "FEM_ConstraintInitialPressure": "fem_pressure",
    "FEM_ConstraintFlowVelocity": "fem_flow", "FEM_ConstraintPlaneRotation": "datum_plane",
    "FEM_ConstraintSectionPrint": "section", "FEM_ConstraintTransform": "local_cs",
    "FEM_ConstraintFixed": "fem_fixed", "FEM_ConstraintRigidBody": "fem_fixed", "FEM_ConstraintDisplacement": "fem_displacement",
    "FEM_ConstraintContact": "fem_contact", "FEM_ConstraintTie": "fem_contact", "FEM_ConstraintSpring": "fem_spring",
    "FEM_ConstraintForce": "fem_force", "FEM_ConstraintPressure": "fem_pressure", "FEM_ConstraintCentrif": "fem_centrif",
    "FEM_ConstraintSelfWeight": "fem_gravity", "FEM_ConstraintInitialTemperature": "fem_temperature",
    "FEM_ConstraintHeatflux": "fem_heatflux", "FEM_ConstraintTemperature": "fem_temperature",
    "FEM_ConstraintBodyHeatSource": "fem_heat_source",
    "FEM_MeshNetgenFromShape": "fem_mesh", "FEM_MeshGmshFromShape": "fem_mesh", "FEM_MeshRegion": "fem_mesh_region",
    "FEM_MeshGroup": "fem_mesh_region", "FEM_FEMMesh2Mesh": "fem_mesh",
    "FEM_EquationFlow": "fem_flow", "FEM_EquationFlux": "fem_heatflux", "FEM_EquationHeat": "fem_temperature",
    "FEM_SolverControl": "fem_solver", "FEM_SolverRun": "fem_run",
    "FEM_ResultsPurge": "fem_purge", "FEM_ResultShow": "fem_result", "FEM_PostApplyChanges": "solve",
    "FEM_PostPipelineFromResult": "fem_result", "FEM_PostBranchFilter": "fem_filter", "FEM_PostFilterWarp": "fem_warp",
    "FEM_PostFilterClipScalar": "section", "FEM_PostFilterCutFunction": "section", "FEM_PostFilterClipRegion": "section",
    "FEM_PostFilterContours": "fem_contours", "FEM_PostFilterGlyph": "fem_glyph", "FEM_PostFilterDataAlongLine": "fem_plot",
    "FEM_PostFilterLinearizedStresses": "fem_plot", "FEM_PostFilterDataAtPoint": "fem_plot",
    "FEM_PostFilterCalculator": "fem_equation", "FEM_ClippingPlaneAdd": "section", "FEM_ClippingPlaneRemoveAll": "section",
    "FEM_Examples": "help",
})
WORKBENCH_ICONS.update(variants("FEM_CompEmConstraints", *["fem_em"] * 4))
WORKBENCH_ICONS.update(variants("FEM_MeshGMSHRefinement", *["fem_mesh_region"] * 8))
WORKBENCH_ICONS.update(variants("FEM_CompSolvers", *["fem_solver"] * 4))
WORKBENCH_ICONS.update(variants("FEM_CompMechEquations", "fem_equation", "fem_equation"))
WORKBENCH_ICONS.update(variants("FEM_CompEmEquations", *["fem_equation"] * 5))
WORKBENCH_ICONS.update(variants("FEM_PostCreateFunctions", "datum_plane", "fem_material", "cylinder", "box"))
WORKBENCH_ICONS.update(variants("FEM_PostVisualization", *["fem_plot"] * 3))


def main():
    icons = K.make_icons()
    for theme in ("light", "dark"):
        out = os.path.join(ADDON, "icons", theme)
        shutil.rmtree(out, ignore_errors=True)
        os.makedirs(out)
        for name in icons:
            with open(os.path.join(out, name + ".svg"), "w") as f:
                f.write(K.svg(name, STYLE, theme, icons) + "\n")
    missing = sorted({v for v in WORKBENCH_ICONS.values()} - set(icons))
    assert not missing, missing
    with open(os.path.join(ADDON, "workbench_icons.json"), "w") as f:
        json.dump({k: v + ".svg" for k, v in sorted(WORKBENCH_ICONS.items())}, f, indent=1)
    print("%d ikon x 2 motywy, %d komend workbenchy" % (len(icons), len(WORKBENCH_ICONS)))


if __name__ == "__main__":
    main()
