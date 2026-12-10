# CadRibbon – plan i lista TODO

Stan na 2026-12-09: wstążka działa (zakładki, grupy, ikony jasne/ciemne, szybki dostęp,
szkic z wyborem płaszczyzny w 3D, zakładki innych workbenchy, odświeżone okno zadań).

## Etap 1 – stabilizacja (najpierw)
- [x] Przenieść testy do repo: `tests/run_tests.sh` (8 testów z asercjami, ok. 1 min).
      Przy okazji wyszły i zostały naprawione: przyciski Prostopadłościan/Walec (w 26.3 to
      warianty komendy grupowej – zapis `komenda#numer`) i klik w płaszczyznę bez wcześniejszego ruchu.
- [x] Sprawdzić na prawdziwym ekranie to, co testowane było tylko wirtualnie:
      podświetlanie i klik płaszczyzn myszą, przybliżanie w trakcie wyboru (OK, 2026-12-09).
- [x] Ekran o dużej rozdzielczości (2576 px): ikony powiększone 28 → 34 px (szybki dostęp 18 → 22 px).
- [x] Przetestować „Obraz referencyjny” (CadRibbon_ImagePlane) – `tests/test_image_plane.py`.
- [x] Kilka brył: klik w ścianę dowolnego komponentu aktywuje jego bryłę; bez aktywnej bryły
      płaszczyzna zakłada nowy komponent; płaszczyzny wystają poza model (`test_multi_body`).
- [x] Jasny motyw FreeCAD: wstążka, lista, okno zadań, płaszczyzny – OK; podpisy płaszczyzn
      ciemne w jasnym motywie (`test_light_theme`).
- [x] Zapis pasków po sesji z nową wersją sprawdzony: ukryte tylko Schowek, Makra, Pojedyncze widoki
      – tak jak przed instalacją dodatku (2026-12-09).

## Etap 2 – szybkie korzyści w stylu Fusion
- [x] Wyszukiwarka komend (przycisk na wstążce i w okrągłym menu) (polskie i angielskie nazwy,
      bez polskich znaków, ostatnio używane na górze) – `cadribbon_search.py`.
- [x] Skróty jak w Fusion – `cadribbon_keys.py`; od 2026-12-10 tylko bez kolizji z FreeCAD:
      szkic R D O X, Part Design E H F M I (L, C, T, P, E, S w szkicu i S wszędzie usunięte).
      Bez zmiany ustawień skrótów FreeCAD; wyłączane prawym klikiem.
- [x] Po wejściu w szkic widok jest prostopadły do szkicu – FreeCAD robi to sam, także dla szkicu
      z nakładki płaszczyzn; pilnuje tego `test_sketch`.

- [x] Okno „CadRibbon – ustawienia, skróty i informacje” (`cadribbon_about.py`): zakładki O dodatku
      (po co, co oferuje, czego nie zmienia, odinstalowanie, wersja), Skróty (ściąga + co zastępują)
      i Ustawienia; otwierane przyciskiem „?”, prawym klikiem na wstążce i z menu Pomoc.

## Etap 3 – większe funkcje
- [x] Oś czasu (timeline) na dole okna (`cadribbon_timeline.py`, `test_timeline`): operacje bryły po kolei,
      znacznik = Tip (przeciąganie, ⏮ ◀ ▶ ⏭, cofanie Ctrl+Z), dwuklik = edycja, menu (wyłącz, nazwa, usuń),
      błędy na czerwono. Od 0.16.0 cały projekt: wszystkie bryły na jednej osi, jeden znacznik ustawia Tip każdej.
- [x] Okno zadań w stylu Fusion (`cadribbon_task.py`, `test_task_panel`): nasze ikony i krótkie tytuły
      sekcji, OK/Anuluj na dole po prawej pod treścią; panel zostaje w doku „Zadania”.
- [~] Okno zadań jako pływające okienko: niewykonalne bezpiecznie (FreeCAD szuka okna przez dok,
      przeniesienie panelu wywala program; szczegóły w CLAUDE.md). W układzie z nakładką FreeCAD panel i tak
      leży nad modelem w prawym górnym rogu, z naszym stylem sekcji i przycisku OK.
      Możliwa bezpieczna alternatywa: stały pływający dok „Zadania” (mechanizm FreeCAD) pokazywany tylko
      podczas operacji – na razie nie (decyzja użytkownika 2026-12-10).
- [x] Okrągłe menu pod prawym przyciskiem w widoku 3D (`cadribbon_radial.py`, `test_radial`): 8 komend,
      „Powtórz” ostatnią, „Menu FreeCAD…”; przeciąganie bez zmian; wyłączane w ustawieniach.
      Działa u użytkownika na FreeCAD z Flatpaka (potwierdzone 2026-12-10).
- [x] Rozbudowa okrągłego menu: komendy zależne od elementu pod kursorem (ściana, krawędź, szkic, bryła),
      lista pod okręgiem (Szukaj, Ukryj, Izoluj, Dopasuj widok, Menu FreeCAD…), okrągłe menu w szkicu
      zamiast menu FreeCAD (gdy żadne narzędzie nie jest aktywne).

## Etap 4 – dopracowanie
- [x] Nowy zestaw ikon w stylu „Bryła 3D” (131 ikon, jasne i ciemne) z własnymi ikonami CAM i złożeń
      na ich zakładkach (`icons/build_icons.py`, plansza w makiecie).
- [x] Ikony dla TechDraw, Draft i FEM (`icons/iconset_wb.py`, 81 nowych ikon; każda komenda z ich pasków
      ma ikonę – sprawdza `test_workbench_tabs`).
- [x] Ekrany makiety (Wstążka, Mapa komend) odświeżone nowymi ikonami (`mockup/icon_assets.json`).
- [x] Okno ustawień wstążki – zakładka „Ustawienia” w oknie CadRibbon.
- [x] Edycja układu wstążki bez kodu: zakładka „Układ wstążki” w oknie ustawień (`LayoutEditor`,
      `test_layout_editor`); zapis w pliku użytkownika poza dodatkiem.
- [ ] Pakiet dla Addon Managera (`package.xml`), wersja angielska nazw – jeśli dodatek ma być
      udostępniony innym.
