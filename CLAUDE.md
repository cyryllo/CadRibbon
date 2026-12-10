# CadRibbon: wstążka w stylu Fusion 360 dla FreeCAD

Dodatek do FreeCAD 26.3, który zastępuje klasyczne paski narzędzi wstążką. Ma zakładki
BRYŁA, SZKIC, POWIERZCHNIA i NARZĘDZIA, grupy z rozwijanymi listami oraz własne ikony.
Plan prac jest w `TODO.md`.

## Zasady pracy
- Opisy commitów piszemy po polsku. Interfejs jest polski i angielski: teksty w kodzie po polsku, opakowane
  w `tr()` z `cadribbon_i18n.py`, a angielski odpowiednik w `freecad/CadRibbon/i18n/en.json` (etykiety układu
  wstążki też). Język: ustawienie dodatku `Language` (pl/en) → język FreeCAD → język systemu, ustalany raz.
  `test_english` (FreeCAD ustawiony na angielski) wypisze teksty bez tłumaczenia i polskie znaki w interfejsie.
  Nie tłumacz identyfikatorów (nazw właściwości FreeCAD, typów, parametrów) ani logów `PrintLog`.
- Po każdej skończonej i przetestowanej zmianie rób commit automatycznie, bez pytania
  (to punkty przywracania). Zdalne repozytorium: github.com/cyryllo/CadRibbon (publiczne, SSH). Wypychaj, gdy użytkownik o to poprosi
  (pozwolił 2026-12-10); przed wypchnięciem sprawdź, czy nie wychodzą dane prywatne.
- Nie kopiujemy ikon ani grafiki Autodesk. Z Fusion bierzemy tylko układ i logikę. W tekstach angielskich
  (interfejs, README, package.xml) nie używamy nazwy „Fusion” jako nazwy funkcji (znak towarowy).
- Publikacja: pakiet dla Menedżera dodatków (`package.xml`, `LICENSE` LGPL-2.1-or-later, `README.md` po angielsku,
  `README.pl.md`). Repozytorium publikuje użytkownik. Zmieniając funkcje: podbij `<version>` i `<date>` w
  `package.xml` razem z `CADRIBBON_VERSION` i dopisz sekcję w `CHANGELOG.md`.
- Dokumentacja: `docs/user-guide.md` (EN), `docs/podrecznik.md` (PL), `docs/development.md` (EN), zrzuty w
  `docs/screenshots/{pl,en}`. Zmieniając funkcje, popraw oba podręczniki; zrzuty odśwież przez
  `tests/run_tests.sh screenshots screenshots_en` i `python3 tests/copy_screenshots.py <katalog wyników>`.
- Przyciski wywołują istniejące komendy FreeCAD. Własne komendy (`CadRibbon_*`) piszemy
  tylko tam, gdzie FreeCAD nie ma odpowiednika albo jego zachowanie jest dalekie od Fusion.

## Struktura
- `freecad/CadRibbon/`: sam dodatek jako pakiet przestrzeni nazw `freecad.CadRibbon` (układ wymagany przez
  Menedżera dodatków). FreeCAD importuje `freecad.CadRibbon.init_gui` przy starcie GUI; w `freecad/` nie ma
  `__init__.py`. Moduły importują się nawzajem względnie (`from . import cadribbon_ui as R`), testy przez
  `from freecad.CadRibbon import …`. Katalog główny repozytorium jest folderem dodatku (`Mod/CadRibbon`).
  - `init_gui.py`: start; woła `cadribbon_ui.boot()`, które czeka na gotowe okno.
  - `cadribbon_ui.py`: wstążka, szybki dostęp, zakładki innych workbenchy,
    ukrywanie pasków, styl okna zadań, menu pod prawym klikiem.
  - `cadribbon_search.py`: wyszukiwarka komend (S).
  - `cadribbon_about.py`: okno O dodatku / Skróty / Ustawienia (przycisk „?”, menu Pomoc).
    Opcje są w `OPTIONS` w `cadribbon_ui.py`, z których korzysta też menu prawego kliku.
    Zmieniając funkcje dodatku, zaktualizuj teksty w `ABOUT_HTML` i podbij `CADRIBBON_VERSION`.
  - `cadribbon_radial.py`: okrągłe menu pod prawym przyciskiem (każdy workbench; nie podczas operacji). Prawe wciśnięcie w widoku 3D
    jest wstrzymywane: ruch myszy oddaje je FreeCAD (przeciąganie), puszczenie bez ruchu otwiera menu.
    Zestaw komend (`RING`) zależy od elementu pod kursorem (`view.getObjectInfo`; zostaje on zaznaczony),
    pod okręgiem lista (`LIST_MODEL`). W edycji szkicu klik idzie do FreeCAD (aktywne narzędzie się kończy);
    gdy FreeCAD pokaże swoje menu kontekstowe (czyli żadne narzędzie nie było aktywne), zamykamy je
    i pokazujemy okrągłe menu szkicu. Wykrywania aktywnego narzędzia szkicu z Pythona nie ma, stąd ta sztuczka.
    FreeCAD otwiera własne menu kontekstowe przy puszczeniu przycisku i blokuje (`exec`), także w testach.
    Odtworzony klik („Menu FreeCAD…”) otwiera je dwa razy (drugie puszczenie dociera w pętli pierwszego menu):
    drugie zamykamy (`_one_menu_only`). W szkicu po prawej leży nakładka panelu zadań: prawdziwe kliki
    w testach celuj w środek widoku. `getObjectInfo` zwraca `SubName` względem `ParentObject` (komponentu).
    Element pod kursorem: najpierw podświetlenie FreeCAD (`getPreselection`), potem próbki wokół kursora
    z pierwszeństwem wierzchołek > krawędź > ściana (sam piksel przy narożniku trafia w krawędź; promień
    w `getObjectInfo` nic nie zmienia). Ścieżki zaznaczenia w 26.x mają nazwy topologiczne
    (`Body.Box.;Vertex7;:M(…);FUS;…,V.Vertex7`): dziel je przez `split_sub`, nie przez ostatnią kropkę.
    Z kompozytorem (Wayland zawsze, X11 gdy jest właściciel `_NET_WM_CM_S0`) okno jest przezroczyste
    (wygładzone rogi, cień) i **bez maski**: KWin rysuje ciemną przerywaną linię wzdłuż krawędzi maski
    przezroczystego okna (zgłoszone przez użytkownika 2026-12-10); bez kompozytora (Xvfb) zwykła maska,
    która nie wygładza krawędzi. Test wymusza tryb przez `cadribbon_radial.TRANSLUCENT`.
  - `cadribbon_keys.py`: skróty Fusion. Filtr zdarzeń aplikacji przechwytuje `ShortcutOverride` i
    `KeyPress`, zanim zadziała skrót FreeCAD. Nie zmienia skrótów w konfiguracji.
  - `cadribbon_task.py`: okno zadań w stylu Fusion. Ikona i nazwa operacji w pierwszej sekcji wg typu
    edytowanego obiektu (`OPERATIONS`), pozostałe sekcje wg klasy (`SECTION_ICONS`), tytuły wielkimi literami.
    OK/Anuluj (`Gui::TaskView::TaskEditControl`) przestawiamy w **tym samym** układzie panelu za obszar
    przewijany (FreeCAD wstawia je na początek przy każdym oknie i sam je stamtąd usuwa); obszar przewijany
    ma maks. wysokość treści, za nim odstęp. Nie przenosimy widżetów do innych rodziców.
    Wyłączenie opcji `StyleTaskPanel` przywraca wygląd FreeCAD (`restore`).
    Każdy dokument ma własny `Gui::TaskView::TaskPanel` (stos w jednym TaskView): bierz widoczny.
    Ostrzeżenie o uszkodzonym kształcie (`check_shapes`, działa też bez stylu): edytowana operacja PartDesign
    z `Shape.isValid() == False` (albo skorupa bez zmiany objętości) → czerwona etykieta nad OK/Anuluj
    (tło malowane w `paintEvent`, bo nakładka nie rysuje tła etykiet z QSS), po zamknięciu okna komunikat
    nad widokiem 3D. Wynik sprawdzania w pamięci wg `hashCode` kształtu.
  - `cadribbon_timeline.py`: oś czasu całego projektu na dole okna. Historie wszystkich brył scalone w jedną
    (`merged_history`: kolejność w bryle zachowana, między bryłami klucz = najmniejsze `ID` od pozycji do końca
    historii bryły, więc operacja wstawiona w środek historii staje na swoim miejscu). Znacznik ustawia `Tip`
    każdej bryły na jej ostatnią operację bryłową przed nim (`move_tips`, jedna transakcja). Oś czasu (`QToolBar` „CadRibbonTimeline” w dolnym obszarze;
    `native_toolbars` pomija paski o nazwie zaczynającej się od „CadRibbon”). Jeden malowany widżet `Strip`
    (bez tworzenia widżetów przy odświeżaniu), stan porównywany co `tick()` (podpis). Znacznik = `body.Tip`;
    przesuwany ręcznie (`move_tip`: Tip + widoczność + transakcja), bo `PartDesign_MoveTip` na szkicu albo
    w nieaktywnej bryle pokazuje okno błędu, które blokuje program. Tip może być None (początek historii).
    Nowa operacja przy cofniętym Tip trafia za Tip, a dalsze się do niej podpinają (PartDesign).
    Obiekty usuniętych dokumentów: sprawdzaj `alive()` przed użyciem (paintEvent przy zamykaniu).
  - `cadribbon_commands.py`: własne komendy: `CadRibbon_NewComponent` (Część z bryłą),
    `CadRibbon_NewSketch` (wybór płaszczyzny
    nakładką 3D) i `CadRibbon_ImagePlane`.
  - `ribbon_layout.json`: układ domyślny zakładek, grup i komend. Plik **generowany**, nie edytuj go ręcznie.
    Układ zmieniony w edytorze („Układ wstążki” w oknie ustawień) leży w
    `<UserAppData>/CadRibbon/ribbon_layout.user.json` i ma pierwszeństwo przed domyślnym (`load_layout`).
    Komendy dodane przez użytkownika mają `"icon": null` i oryginalną ikonę FreeCAD (`command_icon`).
  - `icons/light`, `icons/dark`: ikony SVG (styl B „Bryła 3D”). Pliki **generowane**.
  - `workbench_icons.json`: mapa komenda CAM/złożeń (`komenda` albo `komenda#wariant`) → ikona. Plik **generowany**.
- `mockup/build_mockup.py`: jedyne źródło układu wstążki (`CMDS`, `TABS`). Generuje
  `ribbon_layout.json` i makietę. Uruchamianie: `python3 mockup/build_mockup.py <katalog_makiety>`.
- Ikony: `icons/iconkit.py` i `icons/iconset_more.py` opisują każdą ikonę raz jako kształty z rolami
  (rzut izometryczny; role: bryła, materiał dodany/usuwany, pomocnicze, szkic, wiązania, ścieżki CAM, złącza).
  Wygląd nadaje styl (wybrany B „Bryła 3D”; A i C zostały jako propozycje) i motyw (light/dark).
  `python3 icons/build_icons.py` generuje `freecad/CadRibbon/icons` i `workbench_icons.json`.
  `icons/iconset_cam.py` (CAM) i `icons/iconset_wb.py` (TechDraw, Draft, FEM) to ikony zakładek workbenchy;
  mapa komend w `build_icons.py` (`WORKBENCH_ICONS`, warianty komend grupowych przez `variants()`).
  Po aktualizacji FreeCAD `test_workbench_tabs` wypisze komendy z pasków bez naszej ikony.
  `python3 mockup/build_icon_board.py <katalog_makiety>` tworzy planszę zestawu do makiety.
  Na bryłach strzałki w ciemnym motywie są jasne (`accent.over`, `cut.arrow`): kolorowe zlewały się z bryłą.
- Makieta (canvas): https://claude.ai/artifact/RGbhJnZu7PTAkHSqi9MA8t. Ekrany „Wstążka” i „Mapa” używają ikon
  wgranych do makiety (mapa w `mockup/icon_assets.json`); plansza ikon ma je wbudowane (inline SVG).
## Instalacja u użytkownika
Użytkownik pracuje na FreeCAD 26.3 z Flatpaka (`org.freecad.FreeCAD`) z motywem „FreeCAD Dark”.
Dodatek jest podlinkowany symlinkiem, więc zmiany w repo działają po restarcie FreeCAD:
`~/.var/app/org.freecad.FreeCAD/data/FreeCAD/v26-3/Mod/CadRibbon -> <repo>` (cały katalog repozytorium).
Uruchamianie: `flatpak run org.freecad.FreeCAD`. Przed uruchomieniem sprawdź, czy FreeCAD
już nie działa (`pgrep` łapie też własną linię poleceń, więc nie ufaj mu bezkrytycznie).

## Testy (bez dotykania konfiguracji użytkownika)
- **Uruchom `tests/run_tests.sh` po każdej zmianie, przed commitem.** Wybrane testy: `tests/run_tests.sh sketch ribbon`.
  Cały zestaw trwa ok. 1 min i wypisuje PASS/FAIL z listą niespełnionych sprawdzeń.
- Skrypt raz rozpakowuje AppImage do `~/.cache/cadribbon-tests` (ok. 3 GB). Każdy test dostaje
  osobny `FREECAD_USER_HOME` z kopią `user.cfg` użytkownika i symlinkiem `Mod/CadRibbon` do repozytorium, i działa pod Xvfb.
  Po `ribbon` uruchamia się `check_toolbars_restored` bez dodatku: klasyczne paski muszą wrócić.
- Nowy test: `tests/test_<nazwa>.py` z krokami `@step(opóźnienie_ms)` i `check()` z `tests/harness.py`.
  Dopisz go do listy `ALL` w `run_tests.sh`. Logi i zrzuty trafiają do katalogu wyników.
- Mysz w teście: `click_3d()` i `mouse()` z harness. Przesuwają też prawdziwy kursor, bo bez tego Qt
  wysyła zdarzenia ze starą pozycją i podświetlenie albo klik bywają gubione.
- `test_layout_commands` sprawdza, czy każda komenda z układu istnieje w FreeCAD. Uruchamiaj go
  zwłaszcza po aktualizacji FreeCAD.

## Pułapki FreeCAD 26.3, już rozpoznane
- Motyw ustawia kolory arkuszem QSS, a nie paletą Qt. Ciemny motyw wykrywamy z koloru
  narysowanego paska menu.
- FreeCAD zapamiętuje widoczność pasków (`BaseApp/MainWindow/Toolbars`). Paski ukryte
  przez wstążkę zapisujemy z powrotem jako widoczne w trzech momentach: przy zmianie workbencha,
  przy zamknięciu okna (filtr zdarzeń pokazuje paski, zanim FreeCAD zapisze stan) i przy
  `aboutToQuit`. Do tego przy starcie (`init_gui` → `repair_toolbar_params`) naprawiamy paski
  z listy `HiddenToolbars`. Sam `aboutToQuit` nie wystarczał we Flatpaku: FreeCAD zapisał tam
  paski jako ukryte.
- `run_tests.sh` kopiuje bieżący `user.cfg` użytkownika. Jeśli ten jest już zepsuty, użyj
  `CADRIBBON_USER_CFG=.user.cfg.przed-cadribbon.bak`.
- Workbench może pokazać swoje paski z opóźnieniem. Cykliczny `tick()` chowa je ponownie.
- Płaszczyzny bazowe (Origin) mają stały rozmiar na ekranie, a `fitAll` je pomija. Stąd
  własna nakładka Coin z płaszczyznami w milimetrach i ręczne ustawianie kamery bez animacji.
- Prostopadłościan/walec itp. to warianty komendy grupowej (`PartDesign_CompPrimitiveAdditive`).
  W układzie zapisujemy je jako `komenda#numer`, a dodatek uruchamia je przez `Gui.runCommand(komenda, numer)`.
- `Sketcher_NewSketch` tworzy szkic poza bryłą. W Part Design używamy `PartDesign_NewSketch`.
- Nazwy komend w 26.3: `Sketcher_Projection` (zamiast `Sketcher_External`) i `Assembly_Insert`.
  Modułu Image nie ma.
- **Nie przenoś panelu zadań (TaskView) poza dok „Zadania”.** FreeCAD szuka aktywnego okna zadań przez
  `dock->widget()`: po przeniesieniu `Gui.Control.activeDialog()` zwraca na przemian True/False, a kliknięcie OK
  wywala FreeCAD (segfault). Pływający dok (`setFloating`) działa, ale w trybie nakładki (Overlay) nie wraca
  na miejsce i jego położenie ustala menedżer okien. Nakładka rysuje doki przezroczyście, więc tło karty
  z arkusza stylów się nie pokazuje (sprawdzone 2026-12-10).
- **Nie usuwaj (`deleteLater`) obiektów QtWidgets stworzonych w Pythonie w kodzie wołanym często** i nie dawaj
  widżetom `QGraphicsEffect` z Pythona. U użytkownika (Flatpak, PySide 6.11) FreeCAD padł w
  `QObject::event → destruktor wrappera → Shiboken::Object::destroy` po otwarciach okrągłego menu, które
  co raz usuwało przyciski z cieniem. Teraz przyciski są tworzone raz (pula), a cień maluje `paintEvent`.
- Awarie: `python3 tests/crash_stack.py [PID]` (stos z `coredumpctl` z nazwami funkcji z bibliotek Flatpaka),
  raporty FreeCAD w `~/.var/app/org.freecad.FreeCAD/data/FreeCAD/v26-3/CrashReports/`, a ślad Pythona
  z chwili awarii dopisuje dodatek do `<UserAppData>/CadRibbon/awaria.log` (`faulthandler` w `init_gui.py`).
- Skorupa (`PartDesign::Thickness`) do środka na bryle z zaokrągleniami daje w 26.3 uszkodzony kształt
  (połączenie „Arc”) albo nic nie robi („Intersection”); na zewnątrz działa. Obejście: skorupa przed zaokrągleniem.
- Lista komend w panelu zadań to „task watchers”. Wyłączamy je przez `Gui.Control.clearTaskWatcher()`.
- `wb.name()` potrafi rzucić wyjątek w trakcie przełączania workbencha. Używaj `workbench_name()`.
- `getCameraNode()` wymaga wcześniejszego `from pivy import coin`.
- Nakładka `PySide` w FreeCAD nie ma `QtTest`. W testach używaj `from PySide6 import QtTest`
  (`QTest.keyClick` przechodzi przez obsługę skrótów Qt, a `sendEvent` nie).
- W szkicu FreeCAD ma skróty z pojedynczych liter (C zbieżność, L wymiar poziomy, T styczność,
  P równoległość, S symetria, E równość, H, V…), a poza szkicem sekwencje (S, B / S, F / S, G; V, …; T, …).
  Dodatek przechwytuje **tylko klawisze bez kolizji** (decyzja użytkownika 2026-12-10, zmiana z „wygrywa
  Fusion”): w szkicu R, D, O, X, w Part Design E, H, F, M, I, wszędzie U = wyszukiwarka (U i J to jedyne litery
  bez skrótu i sekwencji w FreeCAD; użytkownik wybrał U).
- Ustawienia dodatku: `User parameter:BaseApp/Preferences/Mod/CadRibbon`
  (`RibbonIconSize` – domyślnie 40, ikony list rozwijanych 0,7 tego rozmiaru, `FusionKeys`, `RecentCommands`, `HiddenToolbars`, `ShowLabels`, `HideToolbars`, `HideTaskWatchers`, `StyleTaskPanel`, `RadialMenu`, `ShowTimeline`).
