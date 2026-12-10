# -*- coding: utf-8 -*-
# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
"""Język interfejsu dodatku: polski albo angielski.

Teksty w kodzie są po polsku; `tr(tekst)` zwraca angielski odpowiednik z `i18n/en.json`, gdy FreeCAD
nie działa po polsku. Język ustala się raz (FreeCAD też zmienia język dopiero po restarcie):
1. ustawienie dodatku `Language` („pl” / „en”) – głównie dla testów,
2. język FreeCAD (Preferencje → Ogólne → Język),
3. język systemu.
Brak tłumaczenia = tekst polski (nic się nie psuje)."""

import json
import os

import FreeCAD as App

HERE = os.path.dirname(os.path.abspath(__file__))
_lang = None
_en = None


def language():
    global _lang
    if _lang is None:
        forced = App.ParamGet("User parameter:BaseApp/Preferences/Mod/CadRibbon").GetString("Language", "").lower()
        if forced in ("pl", "en"):
            _lang = forced
        else:
            name = App.ParamGet("User parameter:BaseApp/Preferences/General").GetString("Language", "")
            if name:
                polish = name.lower().startswith(("polish", "polski", "pl"))
            else:
                try:
                    from PySide import QtCore
                    polish = QtCore.QLocale.system().name().lower().startswith("pl")
                except Exception:
                    polish = os.environ.get("LANG", "").lower().startswith("pl")
            _lang = "pl" if polish else "en"
    return _lang


def english():
    return language() == "en"


def _catalog():
    global _en
    if _en is None:
        try:
            with open(os.path.join(HERE, "i18n", "en.json"), encoding="utf-8") as f:
                _en = json.load(f)
        except Exception:
            _en = {}
    return _en


def tr(text):
    """Tekst w języku interfejsu (polski tekst źródłowy -> angielski, gdy trzeba)."""
    if not text or not english():
        return text
    return _catalog().get(text, text)


def missing(texts):
    """Teksty bez angielskiego tłumaczenia (do testów)."""
    cat = _catalog()
    return sorted({t for t in texts if t and t not in cat})
