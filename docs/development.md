# Developing CadRibbon

## Layout of the repository
| Path | What it is |
|---|---|
| `freecad/CadRibbon/` | The add-on: namespace package `freecad.CadRibbon`, loaded by FreeCAD through `init_gui.py` |
| `freecad/CadRibbon/cadribbon_ui.py` | Ribbon, quick access, workbench tabs, toolbar hiding/restoring, options |
| `…/cadribbon_radial.py` | Radial menu (right click), context detection, sketch radial menu |
| `…/cadribbon_timeline.py` | Timeline (all bodies merged, marker sets every `Body.Tip`) |
| `…/cadribbon_task.py` | Task panel restyling and invalid-shape warnings |
| `…/cadribbon_keys.py` | Single-key shortcuts (only keys FreeCAD does not use) |
| `…/cadribbon_search.py` | Command search |
| `…/cadribbon_commands.py` | Own commands: New component, Create sketch (plane picker), Reference image |
| `…/cadribbon_about.py` | Settings window: About, Shortcuts, Settings, Ribbon layout editor |
| `…/cadribbon_i18n.py`, `…/i18n/en.json` | Polish/English texts (`tr()`) |
| `…/ribbon_layout.json` | Default ribbon layout — **generated** by `mockup/build_mockup.py` |
| `…/icons/{light,dark}`, `…/workbench_icons.json` | Icon set — **generated** by `icons/build_icons.py` |
| `icons/` | Icon sources: shapes with roles in isometric projection (`iconkit.py`, `iconset_*.py`) |
| `mockup/build_mockup.py` | Single source of the ribbon layout (`CMDS`, `TABS`) |
| `tests/` | Tests in real FreeCAD under Xvfb |
| `docs/` | User guide (EN/PL), screenshots, this file |

## Working copy in FreeCAD
Link the repository root as the add-on folder and restart FreeCAD, e.g.

    ln -s ~/src/CadRibbon ~/.local/share/FreeCAD/v26-3/Mod/CadRibbon

FreeCAD imports `freecad.CadRibbon.init_gui` at GUI start-up. Modules import each other relatively
(`from . import cadribbon_ui as R`); tests import `from freecad.CadRibbon import …`.

## Tests
`tests/run_tests.sh [name …]` runs each `tests/test_<name>.py` in a real FreeCAD 26.3 under Xvfb with its own
`FREECAD_USER_HOME` (a copy of your `user.cfg`, the add-on linked in), so your configuration is never touched.
It prints PASS/FAIL with the failed checks; logs and screenshots go to the output folder it prints.

- By default it extracts `~/Pobrane/FreeCAD_26.3-Linux-x86_64.AppImage` to `~/.cache/cadribbon-tests`
  (set `FREECAD_APPIMAGE` for another path); `CADRIBBON_FREECAD=flatpak` uses the Flatpak FreeCAD instead
  (it must not be running).
- `CADRIBBON_USER_CFG=/path/user.cfg` chooses the configuration to copy (`/nonexistent` = FreeCAD defaults).
- Real mouse input (`real_click`, `real_drag`, `real_move`) needs `python-xlib`; the script creates a venv for it.
- A test is a list of `@step(delay_ms)` functions with `check(condition, message)` (see `tests/harness.py`).
  Add new tests to `ALL` in `run_tests.sh`. `test_english` runs with FreeCAD set to English.
- `test_layout_commands` and `test_workbench_tabs` list commands missing after a FreeCAD update.

Crashes: `python3 tests/crash_stack.py [PID]` prints the `coredumpctl` stack with function names (also for
Flatpak libraries); FreeCAD's own reports are in `<user data>/CrashReports`.

## Ribbon layout and icons
- Edit `CMDS`/`TABS` in `mockup/build_mockup.py`, then `python3 mockup/build_mockup.py <out_dir>` to regenerate
  `ribbon_layout.json` (and an HTML mockup in `<out_dir>`).
- Icons are described once as shapes with roles (solid, added/removed material, datum, sketch, constraint,
  CAM path, joint…) and rendered in style B for the light and dark theme: `python3 icons/build_icons.py`.
  Workbench command → icon mapping lives in `WORKBENCH_ICONS` in the same script (`variants()` for group commands).

## Translations
Texts in the code are Polish and wrapped in `tr()`; `freecad/CadRibbon/i18n/en.json` maps them to English
(ribbon layout labels included). The language follows FreeCAD's language; `Mod/CadRibbon/Language` = `pl`/`en`
forces it. `test_english` fails on any text without a translation or Polish characters left in the UI.
Do not translate identifiers (FreeCAD property and type names, parameters) or log messages.

## Screenshots for the documentation
    tests/run_tests.sh screenshots screenshots_en
    python3 tests/copy_screenshots.py <output folder printed by run_tests.sh>

## Things to know about FreeCAD 26.3
`CLAUDE.md` (Polish) collects the pitfalls found so far, e.g.: never move the task view out of the *Tasks* dock
(FreeCAD crashes on OK); do not `deleteLater()` Python-created widgets in frequently called code or give them a
`QGraphicsEffect` (crash in Shiboken); selection sub-names carry topological names (`split_sub`); an inward shell
on a filleted solid fails in FreeCAD.

## Releasing
Bump `CADRIBBON_VERSION` in `cadribbon_ui.py` and `<version>`/`<date>` in `package.xml`, add a section to
`CHANGELOG.md`, run the whole test suite, commit and push. The Addon Manager installs from branch `main`.
