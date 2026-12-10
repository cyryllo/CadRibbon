# CadRibbon – podręcznik

*English version: [user-guide.md](user-guide.md)*

CadRibbon zastępuje klasyczne paski narzędzi FreeCAD wstążką i dodaje kilka narzędzi znanych z nowoczesnych
programów CAD: oś czasu (historię modelu), okrągłe menu zależne od kontekstu, wyszukiwarkę komend i czytelniejsze
okno zadań. Wszystko, co zbudujesz, to zwykły model FreeCAD – pliki otwierają się w FreeCAD z dodatkiem i bez.

- [Instalacja](#instalacja)
- [Okno w skrócie](#okno-w-skrócie)
- [Wstążka](#wstążka)
- [Komponenty i bryły](#komponenty-i-bryły)
- [Szkice](#szkice)
- [Okrągłe menu](#okrągłe-menu)
- [Oś czasu](#oś-czasu)
- [Okno zadań i ostrzeżenia](#okno-zadań-i-ostrzeżenia)
- [Wyszukiwarka komend](#wyszukiwarka-komend)
- [Skróty klawiszowe](#skróty-klawiszowe)
- [Inne workbenche](#inne-workbenche)
- [Ustawienia i własny układ wstążki](#ustawienia-i-własny-układ-wstążki)
- [Język](#język)
- [Odinstalowanie](#odinstalowanie)
- [Gdy coś nie działa](#gdy-coś-nie-działa)

## Instalacja
Wymagania: FreeCAD 26.3 lub nowszy.

**Menedżer dodatków (zalecane).** Do czasu wpisu w oficjalnym indeksie:
1. Przybory → Menedżer dodatków → ⚙ Preferencje → *Własne repozytoria*.
2. Dodaj `https://github.com/cyryllo/CadRibbon`, gałąź `main`.
3. Zainstaluj **CadRibbon** i uruchom FreeCAD ponownie.

**Ręcznie.** Sklonuj albo rozpakuj repozytorium do folderu `Mod` FreeCAD pod nazwą `CadRibbon`, np.
`~/.local/share/FreeCAD/v26-3/Mod/CadRibbon` (Linux), `%APPDATA%\FreeCAD\v26-3\Mod\CadRibbon` (Windows),
`~/Library/Application Support/FreeCAD/v26-3/Mod/CadRibbon` (macOS). Flatpak:
`~/.var/app/org.freecad.FreeCAD/data/FreeCAD/v26-3/Mod/CadRibbon`. Uruchom FreeCAD ponownie.

## Okno w skrócie
![Wstążka, model i oś czasu](screenshots/pl/ribbon.png)

1. **Szybki dostęp** (na lewo od zakładek): strona startowa, nowy, otwórz, zapisz, cofnij, ponów.
2. **Zakładki**: BRYŁA, SZKIC, POWIERZCHNIA, NARZĘDZIA – i zakładka bieżącego workbencha, gdy się na niego
   przełączysz (CAM, złożenia, TechDraw, Draft, FEM…).
3. **Grupy** z przyciskami; strzałka przy nazwie grupy otwiera pełną listę jej komend.
4. Po prawej: **Szukaj komendy**, przycisk **?** (ustawienia, skróty, pomoc) i wybór workbencha.
5. **Oś czasu** na dole: historia całego projektu.

## Wstążka
Zakładka BRYŁA zawiera to, czego potrzeba do modelowania części:

| Grupa | Zawartość |
|---|---|
| UTWÓRZ | Nowa bryła, Nowy komponent, Utwórz szkic, Wyciągnięcie, Wycięcie, Obrót, Otwór; w liście: rowek, przejście, przeciągnięcie, helisa, prostopadłościan, walec, lustro, szyki |
| MODYFIKUJ | Zaokrąglenie, fazowanie, skorupa, pochylenie, operacja logiczna, przesuń / obróć |
| KONSTRUKCJA | Płaszczyzna, oś i punkt pomocniczy, lokalny układ współrzędnych, łącznik geometrii |
| ZŁÓŻ | Nowe złożenie, wstaw komponent, złącza, rozwiąż |
| ZBADAJ | Pomiar, przekrój, sprawdź geometrię |
| WSTAW | Importuj plik, obraz referencyjny |

Podczas edycji szkicu wstążka sama przechodzi na zakładkę **SZKIC** (utwórz, modyfikuj, wiązania, zakończ),
a potem wraca. Prawy klik na wstążce: szybkie opcje (podpisy pod ikonami, rozmiar ikon, klasyczne paski).
Przycisk jest wyszarzony, gdy FreeCAD nie może jeszcze uruchomić komendy (np. zaokrąglenie wymaga krawędzi).

## Komponenty i bryły
- **Nowa bryła** dodaje bryłę Part Design do aktywnego komponentu (albo do dokumentu).
- **Nowy komponent** tworzy Część z bryłą w środku i ustawia ją jako aktywną. Kolejne szkice i operacje trafiają
  do aktywnego komponentu.
- Bryły proste (prostopadłościan, walec…) i elementy pomocnicze działają bez wcześniejszego tworzenia bryły:
  dodatek zakłada komponent albo aktywuje jedyną bryłę w dokumencie.

## Szkice
![Wybór płaszczyzny szkicu](screenshots/pl/new_sketch.png)

**Utwórz szkic** pokazuje płaszczyzny XY, XZ i YZ w widoku 3D zamiast listy: kliknij płaszczyznę albo płaską
ścianę dowolnej bryły. Jeśli płaszczyzna lub ściana jest już zaznaczona, szkic powstaje od razu. `Esc` anuluje.

## Okrągłe menu
![Okrągłe menu na ścianie](screenshots/pl/radial_face.png)

Prawy klik w widoku 3D **bez ruchu myszy** otwiera okrągłe menu (przeciąganie prawym przyciskiem dalej obraca
widok). Komendy zależą od tego, co jest pod kursorem – dodatek najpierw zaznacza ten element:

| Pod kursorem | Komendy |
|---|---|
| płaska ściana | Szkic na ścianie, Wyciągnij ścianę, Wycięcie, Skorupa, Pochylenie, Płaszczyzna odsunięta, Pomiar |
| zakrzywiona ściana | Zaokrąglij / fazuj krawędzie ściany, Oś, Płaszczyzna styczna, Skorupa, Pochylenie, Pomiar |
| krawędź | Zaokrąglenie, Fazowanie, Oś na krawędzi, Punkt na krawędzi, Płaszczyzna prostopadła, Pomiar |
| narożnik | Zaokrąglij narożnik, Fazuj narożnik (wszystkie krawędzie, które się w nim schodzą), Punkt, Układ współrzędnych, Pomiar |
| płaszczyzna / oś / punkt | Elementy pomocnicze oparte na nim, Edytuj |
| szkic | Edytuj szkic, Wyciągnięcie, Obrót, Otwór, Rowek, Wycięcie, Przejście |
| bryła | Aktywuj bryłę, Utwórz szkic, Lustro, szyki, Przesuń / obróć |
| puste miejsce | Utwórz szkic, Wyciągnięcie, Otwór, Pomiar, Przesuń / obróć, Wycięcie, Zaokrąglenie |

Górny przycisk powtarza ostatnią komendę. Lista pod okręgiem: Szukaj komendy, Ukryj zaznaczone, Izoluj
zaznaczone (potem *Zakończ izolację*), Dopasuj widok i **Menu FreeCAD…** (zwykłe menu kontekstowe FreeCAD).

![Okrągłe menu w szkicu](screenshots/pl/sketch.png)

W szkicu, gdy żadne narzędzie nie jest aktywne, okrągłe menu proponuje narzędzia szkicu (linia, prostokąt, okrąg,
łuk, przytnij, wymiar, zakończ szkic) i najczęstsze wiązania. Gdy narzędzie jest aktywne, prawy przycisk kończy je
jak w FreeCAD. Podczas otwartego okna zadań okrągłe menu się nie pokazuje.

## Oś czasu
![Cofnięta oś czasu](screenshots/pl/timeline.png)

Oś czasu pokazuje operacje wszystkich brył w dokumencie na jednej osi (szkice, operacje, elementy pomocnicze):
każda bryła zachowuje swoją kolejność, a między bryłami decyduje kolejność tworzenia. Przy kilku bryłach kolorowa
kreska pod ikoną mówi, do której bryły należy operacja (nazwa bryły i komponentu jest w podpowiedzi). Niebieski
znacznik stoi za ostatnią operacją, która wchodzi do brył (w FreeCAD każda bryła ma swój *Tip*).

- **Przeciągnij znacznik** albo użyj ⏮ ◀ ▶ ⏭, żeby cofnąć lub przywrócić model. Operacje za znacznikiem są
  wyszarzone, ale zostają. Nowa operacja dodana przy cofniętym znaczniku trafia w to miejsce historii, a dalsze
  przeliczają się już z nią.
- **Klik** zaznacza operację, **dwuklik** otwiera jej edycję.
- **Prawy klik**: Edytuj, Przesuń znacznik za tę operację, Wyłącz / Włącz operację, Zmień nazwę, Usuń.
- **Czerwona kreska** pod operacją oznacza błąd albo uszkodzony kształt; podpowiedź mówi, co jest nie tak.
- Przesunięcie znacznika to jeden krok cofania (`Ctrl+Z`). Podczas otwartego okna zadań znacznik się nie rusza.

Przesunięcie znacznika ustawia koniec historii każdej bryły na jej ostatnią operację przed znacznikiem.

## Okno zadań i ostrzeżenia
![Okno zadań](screenshots/pl/task_panel.png)

Okna operacji mają ikonę i krótki tytuł (WYCIĄGNIĘCIE, ZAOKRĄGLENIE…), a **OK i Anuluj stoją na dole po prawej**,
zaraz pod parametrami.

![Ostrzeżenie o uszkodzonym kształcie](screenshots/pl/shell_warning.png)

Gdy operacja się nie uda albo da uszkodzoną bryłę, nad OK pojawia się **czerwony komunikat z podpowiedzią** –
np. FreeCAD nie potrafi zrobić skorupy do środka na bryle z zaokrągleniami (zrób skorupę przed zaokrągleniem).
Jeśli mimo to zatwierdzisz, komunikat pokaże się na kilka sekund nad widokiem 3D, a oś czasu oznaczy operację.

## Wyszukiwarka komend
Naciśnij **U** albo kliknij **Szukaj komendy** na wstążce (albo w okrągłym menu) i wpisz fragment nazwy – po polsku lub angielsku,
z polskimi znakami albo bez. `↑ ↓` wybór, `Enter` uruchamia, `Esc` zamyka. Ostatnio używane są na początku.

## Skróty klawiszowe
Dodatek dodaje skróty jednoklawiszowe tylko tam, gdzie FreeCAD 26.3 nie ma własnych w tym samym miejscu:

| Gdzie | Klawisze |
|---|---|
| Edycja szkicu | `R` prostokąt, `D` wymiar (to samo co w FreeCAD), `O` odsunięcie, `X` linia konstrukcyjna |
| Part Design | `E` wyciągnięcie, `H` otwór, `F` zaokrąglenie, `M` przesuń / obróć, `I` pomiar |
| Wszędzie | `U` wyszukiwarka komend |

Skróty FreeCAD działają jak zwykle (w szkicu `C` zbieżność, `L` wymiar poziomy, `G, L` linia…). Podczas
wpisywania w pola skróty są pomijane. Wyłączysz je w Ustawieniach → *Skróty jak w Fusion*. Podpowiedzi przycisków
na wstążce pokazują skrót każdej komendy.

## Inne workbenche
![Zakładka FEM](screenshots/pl/fem_tab.png)

Po przełączeniu na inny workbench pojawia się jego zakładka zbudowana z jego pasków narzędzi (do sześciu
przycisków na grupę, reszta w liście grupy). CAM, złożenia, TechDraw, Draft i FEM mają ikony CadRibbon, pozostałe
workbenche – ikony FreeCAD. Zakładka znika po powrocie do Part Design.

## Ustawienia i własny układ wstążki
![Edytor układu wstążki](screenshots/pl/layout_editor.png)

Przycisk **?** (albo Pomoc → CadRibbon) otwiera okno z czterema zakładkami:

- **O dodatku** – co robi dodatek i jak go odinstalować.
- **Skróty** – lista klawiszy dla każdego kontekstu.
- **Ustawienia** – skróty, okrągłe menu, podpisy pod ikonami, klasyczne paski, podpowiedzi komend w panelu
  zadań, nowy wygląd okna zadań, oś czasu, rozmiar ikon (małe / średnie / duże).
- **Układ wstążki** – dodawanie dowolnej komendy FreeCAD do grupy, kolejność, *na wstążce* albo *tylko w liście*,
  nowe grupy i zmiana nazwy, usuwanie, *Przywróć domyślny układ*. Twój układ jest zapisany w danych użytkownika
  FreeCAD (`CadRibbon/ribbon_layout.user.json`) i przetrwa aktualizacje.

## Język
Interfejs jest po polsku albo po angielsku, zgodnie z językiem FreeCAD (Preferencje → Ogólne → Język, albo język
systemu). Po zmianie uruchom FreeCAD ponownie.

## Odinstalowanie
Odinstaluj CadRibbon w Menedżerze dodatków (albo usuń folder `Mod/CadRibbon`) i uruchom FreeCAD ponownie.
Klasyczne paski wracają: dodatek pamięta, które paski ukrył, i przywraca dokładnie te. Ustawienia są w parametrach
FreeCAD pod `BaseApp/Preferences/Mod/CadRibbon`.

## Gdy coś nie działa
- **Po usunięciu dodatku nie ma klasycznych pasków.** Włącz je w Widok → Paski narzędzi albo uruchom FreeCAD raz
  z dodatkiem i zaznacz Ustawienia → *Pokaż klasyczne paski narzędzi*.
- **Prawy klik nie otwiera okrągłego menu.** Jest wyłączone w ustawieniach, otwarte jest okno zadań albo mysz
  poruszyła się przy kliknięciu (wtedy obraca widok).
- **Skrót nic nie robi.** Skróty działają w oknie głównym, nie podczas wpisywania w pole, i tylko w swoim
  kontekście (szkic / Part Design).
- **FreeCAD się zamknął.** Dodatek zapisuje ślad błędu w `<dane użytkownika FreeCAD>/CadRibbon/awaria.log`.
  Dołącz go do zgłoszenia na https://github.com/cyryllo/CadRibbon/issues razem z opisem kroków.
