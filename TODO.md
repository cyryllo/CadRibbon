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
- [ ] Po najbliższej sesji z nową wersją (od 510b786) sprawdzić w `user.cfg`, że paski
      (`BaseApp/MainWindow/Toolbars`) są zapisane jako widoczne. Jedna ze starszych sesji zapisała je
      jako ukryte; sesja z 46f758b zapisała już poprawnie. Doszło zabezpieczenie przy zamykaniu
      i naprawa przy starcie.

## Etap 2 – szybkie korzyści w stylu Fusion
- [x] Wyszukiwarka komend pod klawiszem S i przyciskiem na wstążce (polskie i angielskie nazwy,
      bez polskich znaków, ostatnio używane na górze) – `cadribbon_search.py`.
- [x] Skróty jak w Fusion (decyzja: Fusion wygrywa przy konfliktach) – `cadribbon_keys.py`:
      szkic L C R D T O X P, E = zakończ i wyciągnij; Part Design E H F M I; S wszędzie.
      Bez zmiany ustawień skrótów FreeCAD; wyłączane prawym klikiem.
- [ ] Po wejściu w szkic: automatyczny widok prostopadły do szkicu (jeśli FreeCAD tego nie robi).

- [ ] Okno „O wstążce / Skróty” obok ustawień (prawy klik na wstążce i pozycja w menu Pomoc):
      - ściąga skrótów: szkic / Part Design / wszędzie, z aktualnym stanem (włączone/wyłączone),
      - o dodatku: po co powstał (układ i nawyki z Fusion 360 w FreeCAD), co oferuje
        (wstążka, komponenty, szkic z wyborem płaszczyzny w 3D, wyszukiwarka S, skróty,
        zakładki innych workbenchy), czego nie zmienia (komendy i pliki FreeCAD, konfiguracja),
      - jak wyłączyć poszczególne funkcje i jak odinstalować; wersja dodatku.

## Etap 3 – większe funkcje
- [ ] Oś czasu (timeline) na dole okna: operacje bryły po kolei, klik = edycja,
      przeciągnięcie znacznika = zmiana Tip (cofnięcie w historii).
- [ ] Okno zadań jako pływające okienko przy modelu (zamiast panelu przy krawędzi).
- [ ] Menu kontekstowe pod prawym przyciskiem w widoku 3D z najczęstszymi komendami.

## Etap 4 – dopracowanie
- [ ] Własne ikony dla najczęściej używanych workbenchy (CAM, TechDraw).
- [ ] Okno ustawień wstążki (zamiast samego prawego kliku): rozmiar ikon, podpisy, opcje.
- [ ] Edycja układu wstążki bez kodu (dodaj/usuń komendę z grupy).
- [ ] Pakiet dla Addon Managera (`package.xml`), wersja angielska nazw – jeśli dodatek ma być
      udostępniony innym.
