#!/usr/bin/env python3
"""Buduje ikony dodatku (styl B „Bryła 3D”, motyw jasny i ciemny) oraz mapę ikon
dla zakładek CAM i złożeń.

    python3 icons/build_icons.py   ->  CadRibbon/icons/{light,dark}/*.svg
                                       CadRibbon/workbench_icons.json
"""
import json
import os
import shutil

import iconkit as K

STYLE = "B"
HERE = os.path.dirname(os.path.abspath(__file__))
ADDON = os.path.join(HERE, "..", "CadRibbon")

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
