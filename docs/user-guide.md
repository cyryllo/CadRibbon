# CadRibbon user guide

*Polska wersja: [podrecznik.md](podrecznik.md)*

CadRibbon replaces FreeCAD's classic toolbars with a ribbon and adds a few tools known from modern parametric
CAD: a design timeline, a context-sensitive radial menu, command search and a cleaner task panel.
Everything you build is a normal FreeCAD model — files open in FreeCAD with or without the add-on.

- [Installation](#installation)
- [The window at a glance](#the-window-at-a-glance)
- [Ribbon](#ribbon)
- [Components and bodies](#components-and-bodies)
- [Sketches](#sketches)
- [Radial menu](#radial-menu)
- [Timeline](#timeline)
- [Task panel and warnings](#task-panel-and-warnings)
- [Command search](#command-search)
- [Keyboard shortcuts](#keyboard-shortcuts)
- [Other workbenches](#other-workbenches)
- [Settings and your own ribbon layout](#settings-and-your-own-ribbon-layout)
- [Language](#language)
- [Uninstalling](#uninstalling)
- [Troubleshooting](#troubleshooting)

## Installation
Requirements: FreeCAD 26.3 or newer.

**Addon Manager (recommended).** Until CadRibbon is in the official index:
1. Tools → Addon Manager → ⚙ Preferences → *Custom repositories*.
2. Add `https://github.com/cyryllo/CadRibbon`, branch `main`.
3. Install **CadRibbon** and restart FreeCAD.

**Manually.** Clone or unpack the repository into FreeCAD's `Mod` folder as `CadRibbon`, e.g.
`~/.local/share/FreeCAD/v26-3/Mod/CadRibbon` (Linux), `%APPDATA%\FreeCAD\v26-3\Mod\CadRibbon` (Windows),
`~/Library/Application Support/FreeCAD/v26-3/Mod/CadRibbon` (macOS). Flatpak:
`~/.var/app/org.freecad.FreeCAD/data/FreeCAD/v26-3/Mod/CadRibbon`. Restart FreeCAD.

## The window at a glance
![Ribbon, model and timeline](screenshots/en/ribbon.png)

1. **Quick access** (left of the tabs): Start page, New, Open, Save, Undo, Redo.
2. **Tabs**: SOLID, SKETCH, SURFACE, TOOLS — plus a tab for the current workbench when you switch to one
   (CAM, Assembly, TechDraw, Draft, FEM…).
3. **Groups** with buttons; the arrow under a group name opens the full list of its commands.
4. **Search commands**, the **?** button (settings, shortcuts, help) and the workbench selector on the right.
5. **Timeline** at the bottom: the history of the whole project.

## Ribbon
The SOLID tab holds what you need for part modelling:

| Group | Contents |
|---|---|
| CREATE | New body, New component, Create sketch, Extrude, Cut, Revolve, Hole; in the list: Groove, Loft, Sweep, Helix, Box, Cylinder, Mirror, patterns |
| MODIFY | Fillet, Chamfer, Shell, Draft, Boolean, Move / rotate |
| CONSTRUCT | Datum plane, axis, point, local coordinate system, shape binder |
| ASSEMBLE | New assembly, Insert component, joints, Solve |
| INSPECT | Measure, Section view, Check geometry |
| INSERT | Import file, Reference image |

When you edit a sketch the ribbon switches to the **SKETCH** tab (create, modify, constraints, finish) and comes
back afterwards. Right-click the ribbon for quick options (labels under icons, icon size, classic toolbars).
Buttons are greyed out when FreeCAD cannot run the command yet (for example a fillet needs an edge selected).

## Components and bodies
- **New body** adds a PartDesign body to the active component (or to the document).
- **New component** creates a Part with a body inside and activates it — the equivalent of a component in
  other CAD tools. New sketches and features go into the active component.
- Primitives (box, cylinder…) and datum features work without creating a body first: CadRibbon creates a
  component or activates the only body in the document.

## Sketches
![Choosing the sketch plane](screenshots/en/new_sketch.png)

**Create sketch** shows the XY, XZ and YZ planes in the 3D view instead of a list: click a plane or a planar
face of any body. If a plane or face is already selected, the sketch is created right away. `Esc` cancels.

## Radial menu
![Radial menu on a face](screenshots/en/radial_face.png)

Right-click in the 3D view **without moving the mouse** to open the radial menu (right-dragging still rotates
the view as before). The commands depend on what is under the cursor — CadRibbon selects that element first:

| Under the cursor | Commands |
|---|---|
| planar face | Sketch on face, Extrude face, Cut, Shell, Draft, Offset plane, Measure |
| curved face | Fillet / chamfer the face edges, Axis, Tangent plane, Shell, Draft, Measure |
| edge | Fillet, Chamfer, Axis on edge, Point on edge, Perpendicular plane, Measure |
| corner | Fillet corner, Chamfer corner (all edges meeting there), Point at corner, Coordinate system, Measure |
| plane / axis / point | Datum features based on it, Edit |
| sketch | Edit sketch, Extrude, Revolve, Hole, Groove, Cut, Loft |
| body | Activate body, Create sketch, Mirror, patterns, Move / rotate |
| empty space | Create sketch, Extrude, Hole, Measure, Move / rotate, Cut, Fillet |

The top button repeats the last command. The list below the circle offers Search commands, Hide selected,
Isolate selected (then *End isolation*), Fit view and **FreeCAD menu…** (FreeCAD's usual context menu).

![Radial menu in a sketch](screenshots/en/sketch.png)

In a sketch, when no tool is active, the radial menu offers sketch tools (line, rectangle, circle, arc, trim,
dimension, finish sketch) and common constraints. While a tool is active, the right button ends the tool as in
FreeCAD. The radial menu is not shown while a task dialog is open.

## Timeline
![Timeline rolled back](screenshots/en/timeline.png)

The timeline shows the features of every body in the document on one axis (sketches, features, datum
features): each body keeps its own order, and creation order decides between bodies. With several bodies a
coloured bar under each icon tells which body it belongs to (the tooltip names the body and its component). The
blue marker stands after the last feature included in the bodies (in FreeCAD every body has its own *Tip*).

- **Drag the marker** or use ⏮ ◀ ▶ ⏭ to roll the model back or forward. Features after the marker are greyed
  out but kept. A new feature created while rolled back is inserted at the marker, and the later features are
  recomputed on top of it.
- **Click** a feature to select it, **double-click** to edit it.
- **Right-click** a feature: Edit, Move marker after this feature, Suppress / Unsuppress, Rename, Delete.
- A **red bar** under a feature means it failed or produced an invalid shape; the tooltip says why.
- Moving the marker is one undo step (`Ctrl+Z`). The marker cannot be moved while a task dialog is open.

Moving the marker sets the end of every body's history to its last feature before the marker.

## Task panel and warnings
![Task panel](screenshots/en/task_panel.png)

Feature dialogs get the operation's icon and a short title (EXTRUDE, FILLET…), and **OK / Cancel sit at the
bottom right**, right under the parameters.

![Invalid shape warning](screenshots/en/shell_warning.png)

When an operation fails or produces an invalid solid, a **red message with a hint** appears above OK — for
example FreeCAD cannot shell inwards a solid that already has fillets (shell before filleting instead). If you
confirm anyway, the message is shown above the 3D view for a few seconds and the timeline marks the feature.

## Command search
Press **U** or click **Search commands** on the ribbon (or in the radial menu) and type part of a name — English or Polish,
with or without accents. `↑ ↓` select, `Enter` runs, `Esc` closes. Recently used commands come first.

## Keyboard shortcuts
CadRibbon adds single-key shortcuts only where FreeCAD 26.3 has none in the same context:

| Context | Keys |
|---|---|
| Sketch edit | `R` rectangle, `D` dimension (same as FreeCAD), `O` offset, `X` toggle construction |
| Part Design | `E` extrude (pad), `H` hole, `F` fillet, `M` move/rotate, `I` measure |
| Everywhere | `U` command search |

FreeCAD's own shortcuts keep working (in a sketch `C` coincident, `L` horizontal distance, `G, L` line, …).
Shortcuts are ignored while you type in a field. Turn them off in Settings → *Single-key CAD shortcuts*.
The ribbon tooltips show the shortcut of each command.

## Other workbenches
![FEM tab](screenshots/en/fem_tab.png)

Switching to another workbench adds its tab, built from that workbench's toolbars (up to six buttons per group,
the rest in the group list). CAM, Assembly, TechDraw, Draft and FEM use CadRibbon icons; other workbenches keep
FreeCAD's icons. The tab disappears when you go back to Part Design.

## Settings and your own ribbon layout
![Ribbon layout editor](screenshots/en/layout_editor.png)

The **?** button (or Help → CadRibbon) opens a window with four tabs:

- **About** — what the add-on does and how to uninstall it.
- **Shortcuts** — the key list for each context.
- **Settings** — single-key shortcuts, radial menu, labels under icons, classic toolbars, task panel command
  hints, restyled task panel, timeline, icon size (small / medium / large).
- **Ribbon layout** — add any FreeCAD command to a group, reorder, choose *on ribbon* or *list only*, create and
  rename groups, delete, *Restore default layout*. Your layout is saved in FreeCAD's user data folder
  (`CadRibbon/ribbon_layout.user.json`) and survives updates.

## Language
The interface is in English or Polish, following FreeCAD's language (Preferences → General → Language, or the
system language). Restart FreeCAD after changing it.

## Uninstalling
Uninstall CadRibbon in the Addon Manager (or delete the `Mod/CadRibbon` folder) and restart FreeCAD. The
classic toolbars come back: CadRibbon remembers which toolbars it hid and restores exactly those. Settings
live under `BaseApp/Preferences/Mod/CadRibbon` in FreeCAD's parameters.

## Troubleshooting
- **The classic toolbars are gone after removing the add-on.** Use View → Toolbars, or start FreeCAD once with
  CadRibbon installed and enable Settings → *Show classic toolbars*.
- **Right-click does not open the radial menu.** It is off in Settings, a task dialog is open, or you moved the
  mouse while clicking (that rotates the view).
- **A shortcut does nothing.** Shortcuts work only in the main window, not while typing in a field, and only in
  their context (sketch / Part Design).
- **FreeCAD crashed.** CadRibbon writes a Python traceback to `<FreeCAD user data>/CadRibbon/awaria.log`.
  Please attach it to an issue at https://github.com/cyryllo/CadRibbon/issues together with the steps.
