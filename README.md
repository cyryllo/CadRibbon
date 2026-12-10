# CadRibbon

*Polska wersja: [README.pl.md](README.pl.md)*

CadRibbon is a ribbon interface for FreeCAD. It replaces the classic toolbars with a single ribbon of
tabs — **SOLID · SKETCH · SURFACE · TOOLS** — with grouped commands, drop-down lists and one consistent
icon set (light and dark variants, picked to match the theme). The layout follows the workflow of modern
parametric CAD tools: create a sketch, extrude, modify, and keep the design history in view.

Every ribbon button runs an existing FreeCAD command. CadRibbon adds its own commands only where FreeCAD
has no equivalent (new component, sketch-plane picker, image plane).

## Features
- **Ribbon** with tabs and groups (CREATE, MODIFY, CONSTRUCT, ASSEMBLE, INSPECT, INSERT…); the full list of a
  group opens under its name. Other workbenches (CAM, Assembly, TechDraw, Draft, FEM, …) get their own tab built
  from their toolbars; CAM, Assembly, TechDraw, Draft and FEM use CadRibbon icons.
- **Timeline** at the bottom of the window: the history of the active body. Drag the marker (or use ⏮ ◀ ▶ ⏭)
  to roll the model back; a new feature is inserted at the marker. Click selects, double-click edits, right-click
  offers move marker / suppress / rename / delete. Features with errors are marked red.
- **Radial menu** on a right click in the 3D view (no drag): commands for whatever is under the cursor —
  face, edge, corner, plane, axis, sketch, body or empty space — plus repeat-last and a short list (search,
  hide, isolate, fit, FreeCAD menu). In sketch edit it offers sketch tools; right-drag still navigates.
- **Command search** (`S`) over all FreeCAD commands.
- **New sketch without a dialog**: planes appear in the 3D view, click one (or a planar face).
- **Task panel** restyled: operation icon and short title, OK/Cancel at the bottom, and a red warning when an
  operation produces an invalid shape (with a hint, e.g. "shell before fillet").
- **Settings dialog** (the "?" button): options, list of shortcuts, and a ribbon layout editor — add any FreeCAD
  command, reorder, create groups, reset to default. The user layout is stored in FreeCAD's user data folder.

## Keyboard shortcuts (optional, on by default)
| Context | Keys |
|---|---|
| Sketch edit | `L` line, `C` circle, `R` rectangle, `D` dimension, `T` trim, `O` offset, `X` construction, `P` projection, `E` finish sketch and extrude |
| Part Design | `E` extrude (pad), `H` hole, `F` fillet, `M` move/rotate, `I` measure |
| Everywhere | `S` command search |

These keys take precedence over some of FreeCAD's single-letter sketch shortcuts (for example `C` coincident,
`L` horizontal distance, `T` tangent); `H` and `V` keep their FreeCAD meaning. CadRibbon does **not** change your
FreeCAD shortcut configuration — it intercepts the keys only while enabled. Turn them off in the settings
dialog ("Single-key CAD shortcuts") to get FreeCAD's behaviour back.

## What CadRibbon changes in FreeCAD's interface
- It **hides the classic toolbars** of the active workbench while the ribbon is shown. It records which toolbars
  it hid and restores only those (on workbench change, on exit and at the next start), so toolbars you hid
  yourself stay hidden. "Show classic toolbars" in the settings brings them back at any time.
- It installs application-wide event filters for the keyboard shortcuts and the radial menu; both can be
  switched off in the settings.
- On a crash it appends a Python traceback to `<FreeCAD user data>/CadRibbon/awaria.log` (diagnostics only).
- No network access, no telemetry.

Uninstalling (Addon Manager, or removing the folder) returns FreeCAD to its classic toolbars.

## Requirements
FreeCAD 26.3 or newer (developed and tested on 26.3, AppImage and Flatpak). The interface is available in
English and Polish (chosen from FreeCAD's language).

## Installation
Until CadRibbon is listed in the official index: Addon Manager → Preferences → Custom repositories → add
`https://github.com/GITHUB_LOGIN/CadRibbon` with branch `main`, then install CadRibbon and restart FreeCAD.

Manual installation: clone the repository into FreeCAD's `Mod` folder as `CadRibbon`
(e.g. `~/.local/share/FreeCAD/v26-3/Mod/CadRibbon`).

## Development
- Package: `freecad/CadRibbon` (namespace package, loaded by FreeCAD through `init_gui.py`).
- Ribbon layout source: `mockup/build_mockup.py` (generates `freecad/CadRibbon/ribbon_layout.json`).
- Icons: `icons/build_icons.py` (generates the SVG icon set and `workbench_icons.json`).
- Tests run real FreeCAD under Xvfb with an isolated configuration: `tests/run_tests.sh` (see the script header).

## License
LGPL-2.1-or-later, the same as FreeCAD — see `LICENSE`.
CadRibbon is an independent project, not affiliated with or endorsed by the FreeCAD project or Autodesk.
It borrows only general workflow ideas from commercial CAD tools; all icons and graphics are original.
