# Changelog

## 0.16.0 – 2026-12-10
- Timeline covers the whole project: all bodies on one axis (each body keeps its order; a feature inserted
  while rolled back appears at its place), coloured bar per body, one marker sets the end of every body's history.

## 0.15.1 – 2026-12-10
- `U` opens command search everywhere (U has no FreeCAD shortcut or key sequence).

## 0.15.0 – 2026-12-10
- Single-key shortcuts limited to keys FreeCAD does not use: `R D O X` in a sketch, `E H F M I` in Part Design.
  `L C T P E S` in a sketch and the `S` search key were removed.
- Warning in the task panel also when FreeCAD cannot compute an operation (not only for invalid shapes).
- User guide (English and Polish) with screenshots, developer notes.

## 0.14.0 – 2026-12-10
- English interface, chosen from FreeCAD's language (Polish stays available).
- Package for the Addon Manager: `freecad/CadRibbon` namespace layout, `package.xml`, LGPL-2.1-or-later.

## 0.13.0 – 2026-12-10
- CadRibbon icons on the TechDraw, Draft and FEM tabs (81 new icons).
- "New body" button before "New component".

## 0.12.0 – 2026-12-10
- Timeline at the bottom of the window: body history, draggable marker, ⏮ ◀ ▶ ⏭, edit / suppress / rename /
  delete from the timeline, failed features marked red.

## 0.11.0 – 2026-12-10
- Invalid-shape warning in the task panel and above the 3D view.

## 0.10.x – 2026-12-10
- Radial menu: commands for corners, planes, axes, points and curved faces; smoother look; crash fix
  (no Python-created widgets are deleted while the menu is used).

## 0.9.0 – 2026-12-10
- Restyled task panel: operation icon and short title, OK / Cancel at the bottom right.

## 0.8.0 – 2026-12-10
- Radial menu depends on what is under the cursor; list below the circle; radial menu in sketches.

## 0.7.0 and earlier – 2026-12-09/10
- Ribbon with SOLID, SKETCH, SURFACE, TOOLS tabs, tabs for other workbenches, quick access.
- New component, sketch plane picker in the 3D view, primitives without an active body, multiple bodies.
- Command search, single-key shortcuts, settings window, ribbon layout editor, light and dark icon set.
