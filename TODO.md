# CadRibbon – plan i lista TODO

Stan na 2026-12-09: wstążka działa (zakładki, grupy, ikony jasne/ciemne, szybki dostęp,
szkic z wyborem płaszczyzny w 3D, zakładki innych workbenchy, odświeżone okno zadań).

## Etap 1 – stabilizacja (najpierw)
- [ ] Przenieść testy z katalogu tymczasowego do repo (`tests/` + skrypt `run_tests.sh`:
      rozpakowany AppImage, Xvfb, kopia konfiguracji) – każda zmiana sprawdzana tak samo.
- [ ] Sprawdzić na prawdziwym ekranie to, co testowane było tylko wirtualnie:
      podświetlanie i klik płaszczyzn myszą, przybliżanie w trakcie wyboru.
- [ ] Ekran o dużej rozdzielczości (2576 px): czy ikony 28 px nie są za małe; ewentualnie
      skalowanie wg DPI.
- [ ] Przetestować „Obraz referencyjny” (CadRibbon_ImagePlane) – nie był jeszcze uruchomiony.
- [ ] Kilka brył w dokumencie: „Utwórz szkic” bez aktywnej bryły – czy zachowanie jest jasne.
- [ ] Jasny motyw FreeCAD: przejrzeć wstążkę i okno zadań.

## Etap 2 – szybkie korzyści w stylu Fusion
- [ ] Wyszukiwarka komend pod klawiszem S (pole już jest w makiecie): wpisz nazwę → uruchom.
- [ ] Skróty jak w Fusion jako opcjonalny profil: E wyciągnięcie, L linia, C okrąg,
      R prostokąt, D wymiar, F zaokrąglenie, H otwór, Q wycięcie (bez psucia skrótów FreeCAD).
- [ ] Po wejściu w szkic: automatyczny widok prostopadły do szkicu (jeśli FreeCAD tego nie robi).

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
