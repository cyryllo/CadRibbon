# CadRibbon

*English version: [README.md](README.md)*

Wstążka dla FreeCAD 26.3: zakładki **BRYŁA · SZKIC · POWIERZCHNIA · NARZĘDZIA**, grupy
(UTWÓRZ, MODYFIKUJ, KONSTRUKCJA, ZŁÓŻ, ZBADAJ, WSTAW…) z rozwijanymi listami i własne ikony
(jasny i ciemny wariant, dobierany do motywu).

## Jak działa
- Każdy przycisk wywołuje istniejącą komendę FreeCAD (`freecad/CadRibbon/ribbon_layout.json`).
  Komenda z niezaładowanego workbencha (np. złożenia) ładuje go przy pierwszym kliknięciu.
- Bryły proste i elementy pomocnicze bez aktywnej bryły: najpierw powstaje komponent (albo
  aktywuje się jedyna bryła w dokumencie), więc przyciski nie są wyszarzone.
- „Nowy komponent” (CadRibbon_NewComponent): Część (App::Part) z bryłą w środku, od razu aktywna –
  odpowiednik „New Component” z Fusion.
- Szybki dostęp na lewo od zakładek: Start, Nowy, Otwórz, Zapisz, Cofnij, Ponów.
- Wyszukiwarka komend: klawisz S albo „Szukaj komendy” na wstążce; Enter uruchamia.
- Okrągłe menu pod prawym przyciskiem w widoku 3D (każdy workbench): komendy zależne od elementu pod
  kursorem (płaska/zakrzywiona ściana, krawędź, narożnik, płaszczyzna, oś, punkt, szkic, bryła, puste miejsce), „Powtórz” ostatnią i lista pod okręgiem
  (Szukaj komendy, Ukryj zaznaczone, Izoluj / Zakończ izolację, Dopasuj widok, Menu FreeCAD…).
  W szkicu bez aktywnego narzędzia: okrągłe menu szkicu; podczas rysowania prawy przycisk kończy
  narzędzie. Przeciąganie prawym przyciskiem działa jak dotąd; podczas operacji prawy przycisk działa jak w FreeCAD.
- Okno „ustawienia, skróty i informacje”: przycisk „?” na wstążce, prawy klik lub menu Pomoc.
- Skróty jak w Fusion: w szkicu L linia, C okrąg, R prostokąt, D wymiar, T przytnij, O odsunięcie,
  X konstrukcyjna, P rzutuj, E zakończ i wyciągnij; w Part Design E wyciągnięcie, H otwór,
  F zaokrąglenie, M przesuń, I pomiar. Nie działają przy wpisywaniu w pola; wyłączane prawym klikiem.
- „Utwórz szkic” (CadRibbon_NewSketch): bez okna z listą – płaszczyzny pojawiają się w widoku 3D,
  klikasz płaszczyznę lub płaską ścianę (Esc anuluje). Brak bryły → zostaje założona.
- Okno zadań w stylu Fusion (`cadribbon_task.py`): ikona i krótka nazwa operacji w nagłówku, nasze ikony
  sekcji, tytuły wielkimi literami, OK i Anuluj na dole po prawej pod parametrami (opcja „Nowy wygląd okna zadań”).
- Oś czasu na dole okna (`cadribbon_timeline.py`): historia aktywnej bryły, znacznik = koniec historii (Tip);
  przeciąganie znacznika i ⏮ ◀ ▶ ⏭ cofają model, nowa operacja trafia w miejsce znacznika; klik zaznacza,
  dwuklik edytuje, prawy klik: przesuń znacznik, wyłącz/włącz, zmień nazwę, usuń; błędy na czerwono.
- Ostrzeżenie o uszkodzonym kształcie: czerwony komunikat nad OK (i po zatwierdzeniu nad widokiem 3D), gdy
  operacja da zepsutą bryłę albo skorupa nic nie zmieni – z podpowiedzią, co zrobić.
- Podpowiedzi komend workbenchy w panelu zadań („Narzędzia do modelowania”) są wyłączone.
- Podczas edycji szkicu wstążka sama przechodzi na zakładkę SZKIC, po wyjściu wraca.
- Inne workbenche (CAM, Draft, FEM, TechDraw…) dostają własną zakładkę zbudowaną z ich pasków
  narzędzi (skróty FreeCAD). CAM, złożenia, TechDraw, Draft i FEM mają nasze ikony (`workbench_icons.json`),
  pozostałe workbenche – oryginalne. Zakładka znika po powrocie do Part Design.
- Klasyczne paski narzędzi są ukryte. Dodatek zapisuje je w konfiguracji jako widoczne,
  więc po jego usunięciu FreeCAD wygląda tak jak wcześniej.
- Prawy klik na wstążce: podpisy pod ikonami, klasyczne paski, rozmiar ikon.

## Instalacja
- Menedżer dodatków FreeCAD: Ustawienia → Własne repozytoria → `https://github.com/cyryllo/CadRibbon`, gałąź `main`
  (do czasu wpisu w oficjalnym indeksie).
- Ręcznie (np. Flatpak, wersja deweloperska): link do całego katalogu repozytorium:

      ln -s ~/Projekty/freecad_interface ~/.var/app/org.freecad.FreeCAD/data/FreeCAD/v26-3/Mod/CadRibbon

Usunięcie: odinstaluj w Menedżerze dodatków albo skasuj ten link. Klasyczne paski wracają same.

## Zmiana układu i ikon
- Bez kodu: okno „?” → zakładka „Układ wstążki” (dodawanie dowolnych komend FreeCAD, kolejność,
  przycisk / tylko lista, grupy, przywracanie domyślnego). Zapis w `<dane FreeCAD>/CadRibbon/`.
- Układ: `mockup/build_mockup.py` (generuje `ribbon_layout.json` i makietę).
- Ikony: `icons/build_icons.py` (styl „Bryła 3D”; generuje `freecad/CadRibbon/icons/light`, `…/dark` i `workbench_icons.json`).

## Licencja
LGPL-2.1-or-later (jak FreeCAD) – pełny tekst w pliku `LICENSE`. Dodatek nie jest związany z Autodesk;
z programów komercyjnych bierze tylko ogólny układ pracy, bez ich ikon i grafiki.
