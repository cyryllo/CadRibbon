# CadRibbon: wstążka w stylu Fusion 360 dla FreeCAD

Dodatek do FreeCAD 26.3, który zastępuje klasyczne paski narzędzi wstążką. Ma zakładki
BRYŁA, SZKIC, POWIERZCHNIA i NARZĘDZIA, grupy z rozwijanymi listami oraz własne ikony.
Plan prac jest w `TODO.md`.

## Zasady pracy
- Interfejs i opisy commitów piszemy po polsku.
- Po każdej skończonej i przetestowanej zmianie rób commit automatycznie, bez pytania
  (to punkty przywracania). Nie wypychaj zmian: repozytorium nie ma zdalnego.
- Nie kopiujemy ikon ani grafiki Autodesk. Z Fusion bierzemy tylko układ i logikę.
- Przyciski wywołują istniejące komendy FreeCAD. Własne komendy (`CadRibbon_*`) piszemy
  tylko tam, gdzie FreeCAD nie ma odpowiednika albo jego zachowanie jest dalekie od Fusion.

## Struktura
- `CadRibbon/`: sam dodatek (folder modułu FreeCAD).
  - `InitGui.py`: start; woła `cadribbon_ui.boot()`, które czeka na gotowe okno.
  - `cadribbon_ui.py`: wstążka, szybki dostęp, zakładki innych workbenchy,
    ukrywanie pasków, styl okna zadań, menu pod prawym klikiem.
  - `cadribbon_commands.py`: własne komendy: `CadRibbon_NewComponent` (Część z bryłą),
    `CadRibbon_NewSketch` (wybór płaszczyzny
    nakładką 3D) i `CadRibbon_ImagePlane`.
  - `ribbon_layout.json`: układ zakładek, grup i komend. Plik **generowany**, nie edytuj go ręcznie.
  - `icons/light`, `icons/dark`: ikony SVG. Pliki **generowane**.
- `mockup/build_mockup.py`: jedyne źródło układu wstążki (`CMDS`, `TABS`). Generuje
  `ribbon_layout.json` i makietę. Uruchamianie: `python3 mockup/build_mockup.py <katalog_makiety>`.
- `icons/gen_icons.py`: rysuje ikony w dwóch paletach (light/dark). Uruchamianie: `python3 icons/gen_icons.py`.
- Makieta (canvas): https://claude.ai/artifact/RGbhJnZu7PTAkHSqi9MA8t. Jej ikony to
  wgrane wcześniej zasoby, a ich identyfikatory są w `ICON_IDS` w `build_mockup.py`.

## Instalacja u użytkownika
Użytkownik pracuje na FreeCAD 26.3 z Flatpaka (`org.freecad.FreeCAD`) z motywem „FreeCAD Dark”.
Dodatek jest podlinkowany symlinkiem, więc zmiany w repo działają po restarcie FreeCAD:
`~/.var/app/org.freecad.FreeCAD/data/FreeCAD/v26-3/Mod/CadRibbon -> <repo>/CadRibbon`.
Uruchamianie: `flatpak run org.freecad.FreeCAD`. Przed uruchomieniem sprawdź, czy FreeCAD
już nie działa (`pgrep` łapie też własną linię poleceń, więc nie ufaj mu bezkrytycznie).

## Testy (bez dotykania konfiguracji użytkownika)
- Rozpakuj `~/Pobrane/FreeCAD_26.3-Linux-x86_64.AppImage` (`--appimage-extract`) do katalogu tymczasowego.
- Uruchom: `FREECAD_USER_HOME=<tmp>/fchome xvfb-run -a -s "-screen 0 1600x1000x24" squashfs-root/AppRun test.py`.
  W `fchome/` umieść kopię `user.cfg` użytkownika i symlink `Mod/CadRibbon`.
- Skrypt testowy steruje GUI przez `QTimer`, zapisuje log i zrzuty ekranu
  (`QApplication.primaryScreen().grabWindow(0)`), a na końcu zamyka okno.
- Kliknięcia w widoku 3D: `QMouseEvent` do `ActiveView.graphicsView().viewport()`, pozycja z
  `getPointOnViewport` (oś Y odwrócona).
- Dotychczasowe testy są w katalogu tymczasowym. Przeniesienie ich do `tests/` to pierwszy punkt `TODO.md`.

## Pułapki FreeCAD 26.3, już rozpoznane
- Motyw ustawia kolory arkuszem QSS, a nie paletą Qt. Ciemny motyw wykrywamy z koloru
  narysowanego paska menu.
- FreeCAD zapamiętuje widoczność pasków (`BaseApp/MainWindow/Toolbars`). Paski ukryte
  przez wstążkę zapisujemy z powrotem jako widoczne, przy zmianie workbencha i przy `aboutToQuit`.
- Workbench może pokazać swoje paski z opóźnieniem. Cykliczny `tick()` chowa je ponownie.
- Płaszczyzny bazowe (Origin) mają stały rozmiar na ekranie, a `fitAll` je pomija. Stąd
  własna nakładka Coin z płaszczyznami w milimetrach i ręczne ustawianie kamery bez animacji.
- `Sketcher_NewSketch` tworzy szkic poza bryłą. W Part Design używamy `PartDesign_NewSketch`.
- Nazwy komend w 26.3: `Sketcher_Projection` (zamiast `Sketcher_External`) i `Assembly_Insert`.
  Modułu Image nie ma.
- Lista komend w panelu zadań to „task watchers”. Wyłączamy je przez `Gui.Control.clearTaskWatcher()`.
- `wb.name()` potrafi rzucić wyjątek w trakcie przełączania workbencha. Używaj `workbench_name()`.
- `getCameraNode()` wymaga wcześniejszego `from pivy import coin`.
- Ustawienia dodatku: `User parameter:BaseApp/Preferences/Mod/CadRibbon`
  (`IconSize`, `ShowLabels`, `HideToolbars`, `HideTaskWatchers`, `StyleTaskPanel`).
