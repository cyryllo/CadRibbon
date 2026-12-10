# CadRibbon

Wstążka dla FreeCAD 26.3: zakładki **BRYŁA · SZKIC · POWIERZCHNIA · NARZĘDZIA**, grupy
(UTWÓRZ, MODYFIKUJ, KONSTRUKCJA, ZŁÓŻ, ZBADAJ, WSTAW…) z rozwijanymi listami i własne ikony
(jasny i ciemny wariant, dobierany do motywu).

## Jak działa
- Każdy przycisk wywołuje istniejącą komendę FreeCAD (`ribbon_layout.json`).
  Komenda z niezaładowanego workbencha (np. złożenia) ładuje go przy pierwszym kliknięciu.
- Bryły proste i elementy pomocnicze bez aktywnej bryły: najpierw powstaje komponent (albo
  aktywuje się jedyna bryła w dokumencie), więc przyciski nie są wyszarzone.
- „Nowy komponent” (CadRibbon_NewComponent): Część (App::Part) z bryłą w środku, od razu aktywna –
  odpowiednik „New Component” z Fusion.
- Szybki dostęp na lewo od zakładek: Start, Nowy, Otwórz, Zapisz, Cofnij, Ponów.
- Wyszukiwarka komend: klawisz S albo „Szukaj komendy” na wstążce; Enter uruchamia.
- Okrągłe menu pod prawym przyciskiem w widoku 3D (każdy workbench): 8 najczęstszych komend, „Powtórz”
  ostatnią i „Menu FreeCAD…”. Przeciąganie prawym przyciskiem działa jak dotąd; w szkicu i podczas
  operacji prawy przycisk działa jak w FreeCAD.
- Okno „ustawienia, skróty i informacje”: przycisk „?” na wstążce, prawy klik lub menu Pomoc.
- Skróty jak w Fusion: w szkicu L linia, C okrąg, R prostokąt, D wymiar, T przytnij, O odsunięcie,
  X konstrukcyjna, P rzutuj, E zakończ i wyciągnij; w Part Design E wyciągnięcie, H otwór,
  F zaokrąglenie, M przesuń, I pomiar. Nie działają przy wpisywaniu w pola; wyłączane prawym klikiem.
- „Utwórz szkic” (CadRibbon_NewSketch): bez okna z listą – płaszczyzny pojawiają się w widoku 3D,
  klikasz płaszczyznę lub płaską ścianę (Esc anuluje). Brak bryły → zostaje założona.
- Podpowiedzi komend workbenchy w panelu zadań („Narzędzia do modelowania”) są wyłączone.
- Podczas edycji szkicu wstążka sama przechodzi na zakładkę SZKIC, po wyjściu wraca.
- Inne workbenche (CAM, Draft, FEM, TechDraw…) dostają własną zakładkę zbudowaną z ich pasków
  narzędzi (oryginalne ikony i skróty). Znika po powrocie do Part Design.
- Klasyczne paski narzędzi są ukryte. Dodatek zapisuje je w konfiguracji jako widoczne,
  więc po jego usunięciu FreeCAD wygląda tak jak wcześniej.
- Prawy klik na wstążce: podpisy pod ikonami, klasyczne paski, rozmiar ikon.

## Instalacja (Flatpak)
    ln -s ~/Projekty/freecad_interface/CadRibbon ~/.var/app/org.freecad.FreeCAD/data/FreeCAD/v26-3/Mod/CadRibbon

Usunięcie: skasuj ten link.

## Zmiana układu i ikon
- Bez kodu: okno „?” → zakładka „Układ wstążki” (dodawanie dowolnych komend FreeCAD, kolejność,
  przycisk / tylko lista, grupy, przywracanie domyślnego). Zapis w `<dane FreeCAD>/CadRibbon/`.
- Układ: `../mockup/build_mockup.py` (generuje `ribbon_layout.json` i makietę).
- Ikony: `../icons/build_icons.py` (styl „Bryła 3D”; generuje `icons/light`, `icons/dark` i `workbench_icons.json`).
