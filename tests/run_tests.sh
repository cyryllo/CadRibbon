#!/usr/bin/env bash
# SPDX-License-Identifier: LGPL-2.1-or-later
# Testy CadRibbon w prawdziwym FreeCAD 26.3, na wirtualnym ekranie (Xvfb),
# każdy z osobnym katalogiem ustawień – konfiguracja użytkownika nie jest zmieniana.
#
#   tests/run_tests.sh              wszystkie testy
#   tests/run_tests.sh sketch ribbon  wybrane (nazwa bez test_ i .py)
#
# Zmienne (opcjonalne):
#   FREECAD_APPIMAGE      AppImage FreeCAD (domyślnie ~/Pobrane/FreeCAD_26.3-Linux-x86_64.AppImage)
#   CADRIBBON_TEST_CACHE  gdzie rozpakować AppImage, ok. 3 GB (domyślnie ~/.cache/cadribbon-tests)
#   CADRIBBON_USER_CFG    konfiguracja kopiowana do testów (domyślnie user.cfg z Flatpaka)
#   CADRIBBON_TEST_OUT    katalog na wyniki, logi i zrzuty (domyślnie nowy katalog w /tmp)
#   CADRIBBON_FREECAD     appimage (domyślnie) albo flatpak – FreeCAD użytkownika (musi być zamknięty)
set -u

REPO=$(cd "$(dirname "$0")/.." && pwd)
TESTS="$REPO/tests"
APPIMAGE=${FREECAD_APPIMAGE:-$HOME/Pobrane/FreeCAD_26.3-Linux-x86_64.AppImage}
CACHE=${CADRIBBON_TEST_CACHE:-$HOME/.cache/cadribbon-tests}
CFG_DIR=$HOME/.var/app/org.freecad.FreeCAD/config/FreeCAD/v26-3
USER_CFG=${CADRIBBON_USER_CFG:-$CFG_DIR/user.cfg}
if [ "${CADRIBBON_FREECAD:-appimage}" = flatpak ]; then
    # Flatpak ma prywatny /tmp – wyniki i katalogi ustawień muszą być w katalogu domowym
    OUT=${CADRIBBON_TEST_OUT:-$CACHE/flatpak-out}
    case "$OUT" in /tmp/*) echo "Tryb flatpak: CADRIBBON_TEST_OUT nie może być w /tmp"; exit 2 ;; esac
    rm -rf "$OUT"
else
    OUT=${CADRIBBON_TEST_OUT:-$(mktemp -d "${TMPDIR:-/tmp}/cadribbon-tests.XXXXXX")}
fi
mkdir -p "$OUT"

for tool in xvfb-run python3; do
    command -v "$tool" >/dev/null || { echo "Brak programu: $tool"; exit 2; }
done

# --- FreeCAD z AppImage (rozpakowany raz, ponownie tylko gdy AppImage się zmieni) ---
APP="$CACHE/squashfs-root/AppRun"
STAMP="$CACHE/source.txt"
if [ -f "$APPIMAGE" ]; then
    SIG="$(realpath "$APPIMAGE") $(stat -c %s-%Y "$APPIMAGE")"
    if [ ! -x "$APP" ] || { [ -f "$STAMP" ] && [ "$(cat "$STAMP")" != "$SIG" ]; }; then
        echo "Rozpakowuję $(basename "$APPIMAGE") do $CACHE (jednorazowo, ok. 1 min)…"
        rm -rf "$CACHE/squashfs-root"
        mkdir -p "$CACHE"
        (cd "$CACHE" && "$APPIMAGE" --appimage-extract >/dev/null) || { echo "Nie udało się rozpakować AppImage"; exit 2; }
    fi
    echo "$SIG" > "$STAMP"
elif [ ! -x "$APP" ]; then
    echo "Brak FreeCAD: ustaw FREECAD_APPIMAGE (szukano $APPIMAGE)"; exit 2
fi

# --- prawdziwe kliknięcia przez serwer X (XTest) – środowisko z python-xlib w cache ---
XPY="$CACHE/xvenv/bin/python"
if [ ! -x "$XPY" ] || ! "$XPY" -c "import Xlib" 2>/dev/null; then
    python3 -m venv "$CACHE/xvenv" >/dev/null 2>&1 && "$CACHE/xvenv/bin/pip" install -q python-xlib >/dev/null 2>&1
fi
if "$XPY" -c "import Xlib" 2>/dev/null; then
    export CADRIBBON_XINPUT_PY="$XPY"
else
    echo "Uwaga: brak python-xlib – testy prawdziwych kliknięć zostaną pominięte"
fi

# --- katalog ustawień dla jednego testu ---
make_home() {  # make_home <katalog> <z dodatkiem: 1/0> [bez konfiguracji użytkownika: 1]
    rm -rf "$1"
    mkdir -p "$1/Mod"
    if [ "${3:-0}" != 1 ]; then
        [ -f "$USER_CFG" ] && cp "$USER_CFG" "$1/user.cfg"
        [ -f "$CFG_DIR/system.cfg" ] && cp "$CFG_DIR/system.cfg" "$1/system.cfg"
    fi
    rm -f "$1/Mod/CadRibbon"
    [ "$2" = 1 ] && ln -s "$REPO" "$1/Mod/CadRibbon"  # cały katalog repozytorium (pakiet freecad/CadRibbon)
    return 0
}

FAILED=0
PASSED=0
run_one() {  # run_one <nazwa> <skrypt> <katalog ustawień> <z dodatkiem: 1/0>
    local name=$1 script=$2 home=$3 addon=$4
    local log="$OUT/$name.freecad.log"
    rm -f "$OUT/$name.result.json"
    if [ "${CADRIBBON_FREECAD:-appimage}" = flatpak ]; then
        # FreeCAD użytkownika z Flatpaka (musi być zamknięty – Flatpak nie uruchomi drugiej kopii)
        timeout 120 xvfb-run -a -s "-screen 0 1600x1000x24" flatpak run \
            --env=CADRIBBON_TEST_OUT="$OUT" --env=CADRIBBON_TEST_NAME="$name" --env=CADRIBBON_TESTS_DIR="$TESTS" \
            --env=CADRIBBON_EXPECT_ADDON="$addon" --env=FREECAD_USER_HOME="$home" \
            --env=CADRIBBON_XINPUT_PY="${CADRIBBON_XINPUT_PY:-}" \
            org.freecad.FreeCAD "$TESTS/$script" >"$log" 2>&1
    else
        CADRIBBON_TEST_OUT="$OUT" CADRIBBON_TEST_NAME="$name" CADRIBBON_TESTS_DIR="$TESTS" \
        CADRIBBON_EXPECT_ADDON="$addon" FREECAD_USER_HOME="$home" \
            timeout 120 xvfb-run -a -s "-screen 0 1600x1000x24" "$APP" "$TESTS/$script" >"$log" 2>&1
    fi
    python3 - "$OUT" "$name" "$log" <<'PY'
import json, os, sys
out, name, log = sys.argv[1:4]
path = os.path.join(out, name + ".result.json")
text = open(log, errors="replace").read()
problems = []
if not os.path.exists(path):
    problems.append("brak wyniku – FreeCAD padł albo przekroczono czas (%s)" % log)
    result = {"checks": 0, "fails": []}
else:
    result = json.load(open(path))
    problems += result["fails"]
if "Traceback" in text:
    problems.append("wyjątki Pythona w konsoli FreeCAD (%s)" % log)
if problems:
    print("FAIL  %-26s" % name)
    for p in problems:
        print("      - " + p.replace("\n", "\n        "))
    sys.exit(1)
print("PASS  %-26s %d sprawdzeń" % (name, result["checks"]))
PY
    if [ $? -eq 0 ]; then PASSED=$((PASSED + 1)); else FAILED=$((FAILED + 1)); fi
}

ALL="ribbon layout_commands sketch component multi_body search_keys radial about layout_editor workbench_tabs task_panel timeline image_plane light_theme english"
# testy na domyślnej konfiguracji FreeCAD (bez ustawień użytkownika)
DEFAULT_CONFIG_TESTS="light_theme"
# testy z FreeCAD ustawionym na angielski (dodatek wybiera wtedy angielski interfejs)
ENGLISH_TESTS="english screenshots_en"
SELECTED=${*:-$ALL}

for t in $SELECTED; do
    home="$OUT/home-$t"
    fresh=0
    case " $DEFAULT_CONFIG_TESTS " in *" $t "*) fresh=1 ;; esac
    make_home "$home" 1 "$fresh"
    case " $ENGLISH_TESTS " in
        *" $t "*) python3 "$TESTS/set_param.py" "$home/user.cfg" BaseApp/Preferences/General Language English ;;
    esac
    run_one "$t" "test_$t.py" "$home" 1
    if [ "$t" = ribbon ]; then
        # ta sama konfiguracja, ale bez dodatku: klasyczne paski muszą wrócić
        rm -f "$home/Mod/CadRibbon"
        run_one "toolbars_restored" "check_toolbars_restored.py" "$home" 0
    fi
done

echo
echo "Wynik: $PASSED zaliczonych, $FAILED niezaliczonych.  Logi i zrzuty: $OUT"
[ "$FAILED" -eq 0 ]
