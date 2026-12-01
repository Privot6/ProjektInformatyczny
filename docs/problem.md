# Problem projektu

## Użytkownik i decyzja

AeroRun wspiera biegaczy, rowerzystów, spacerowiczów i trenerów planujących aktywność na świeżym powietrzu w Rzeszowie. Użytkownik chce porównać warunki w poszczególnych godzinach dnia i zdecydować, czy trenować, ograniczyć wysiłek czy przełożyć wyjście.

Rozwiązanie ma zgromadzić prognozę jakości powietrza i pogody w jednym miejscu oraz przedstawić ocenę warunków i rekomendację godziny treningu. Ostateczną decyzję podejmuje użytkownik.

## Obecna trudność

Prognozy jakości powietrza i pogody są rozproszone w osobnych serwisach. Użytkownik musi sam powiązać dobową prognozę PM10 z godzinową temperaturą, opadami i wiatrem. Same wartości nie wskazują jednoznacznie, która godzina będzie najkorzystniejsza. Dodatkową trudnością są różne formaty czasu, brakujące dane i czasowa niedostępność źródeł.

## Zakres problemu

Zakres podstawowy obejmuje miasto Rzeszów (TERYT 1863) oraz prognozę pogody i PM10 dla współrzędnych 50.0413, 21.999. Użytkownik wybiera dzień „Dzisiaj” lub „Jutro” i porównuje dostępne godziny.

## Potrzebne dane

| Informacja | Do czego jest potrzebna? | Minimalny zakres | Format lub częstotliwość | Czy jest dostępna? |
|---|---|---|---|---|
| Prognozowane średnie dobowe stężenie PM10 | Kontekst jakości powietrza oraz wejście do oceny warunków (R1, R2, R5) | Jedna wartość dla wybranego dnia w Rzeszowie; docelowo dzisiaj i jutro | JSON z IOŚ-PIB, jedna wartość na dzień w µg/m³ | tak — zapisana próbka zawiera trzy doby; dostępność konkretnej daty trzeba sprawdzać przy pobieraniu |
| Temperatura powietrza na 2 m | Ocena komfortu w poszczególnych godzinach (R1, R2, R5) | Godziny wybranego dnia dla wskazanych współrzędnych | JSON z Open-Meteo, co godzinę, °C | tak — dostępna w zapisanej próbce |
| Opady | Ocena warunków i wskazanie godzin z opadami (R1, R2, R5) | Godziny wybranego dnia dla wskazanych współrzędnych | JSON z Open-Meteo, suma za poprzednią godzinę w mm | tak — dostępne w zapisanej próbce |
| Prędkość wiatru na 10 m | Ocena warunków w poszczególnych godzinach (R1, R2, R5) | Godziny wybranego dnia dla wskazanych współrzędnych | JSON z Open-Meteo, co godzinę, km/h | tak — dostępna w zapisanej próbce |
| Historyczne pomiary PM10 i odpowiadające im dane pogodowe | Analiza zależności, uczenie modelu i ocena jego błędu (R4) | Wspólny okres dla Rzeszowa, kompletne obserwacje i chronologicznie wydzielony zbiór testowy | Pomiary GIOŚ i dane Open-Meteo we wspólnej rozdzielczości czasowej | częściowo — zapisano dane do eksperymentów, ale zakres nie wystarcza do oceny działania w różnych porach roku |
| Ocena warunków i rekomendacja treningowa | Porównanie godzin i wsparcie decyzji użytkownika (R5) | Wybrany dzień i godziny z kompletem wymaganych danych | Wynik obliczeń: ocena 0–100, etykieta i godzina z najwyższą oceną | nie jako gotowe dane z API — wynik jest wyliczany w projekcie |
| Pochodzenie i czas pobrania danych | Rozpoznanie, czy wynik opiera się na nowym pobraniu, czy zapisanej kopii (R3) | Źródło i czas pobrania dla danego dnia | Metadane odpowiedzi i zapis lokalny | tak — backend przechowuje te informacje wraz z danymi |

Źródła, wyniki sprawdzenia próbki, ograniczenia dostępu i plan pozyskania danych opisano w [docs/data.md](data.md). Rzeczywista [próbka Lab 2](../data/raw/sample.json) zawiera prognozy, a nie syntetyczne scenariusze treningowe.

## Założenia i pytania otwarte

- Prognoza PM10 odnosi się do miasta, a pogoda do komórki modelu dla wskazanych współrzędnych. Warunki na konkretnej trasie mogą się różnić.
- Dane zestawiamy według lokalnej daty w strefie `Europe/Warsaw`. Odpowiedź PM10 zawiera samą datę bez strefy; interpretacja granicy doby według czasu lokalnego pozostaje założeniem wymagającym potwierdzenia u wydawcy.
- Wartość dobowa PM10 jest przypisywana do godzin tej samej lokalnej daty. Oszacowanie modelu nie zmienia znaczenia źródłowej prognozy dobowej.
- Brak PM10, temperatury, wiatru lub opadów oznacza brak podstaw do wyliczenia oceny danej godziny. Zero opadów jest poprawną wartością; braków nie zastępujemy automatycznie zerami ani interpolacją.
- Przy błędzie pobierania można wykorzystać dostępną kopię danego źródła i dnia z SQLite, z informacją o pochodzeniu i czasie pobrania. Jeśli danych nadal brakuje, użytkownik powinien otrzymać odpowiedni komunikat. Archiwalna próbka JSON służy do odtwarzalnej weryfikacji, a nie jako aktualna prognoza.
- Wagi i progi punktacji są założeniami projektu. Jak zmiana tych parametrów wpływa na rekomendacje i czy oceny są zgodne z przyjętymi scenariuszami? Sposób sprawdzania opisano w [eksperymencie punktacji](experiment_scoring.md).
- Jak długi okres danych historycznych jest potrzebny, aby ocenić model w różnych warunkach i porach roku? Dotychczasowe eksperymenty nie rozstrzygają tego pytania.

## Wymagania

Status „potwierdzone” oznacza potrzebę wynikającą z uzgodnionego zakresu karty projektu, a nie zakończony odbiór aplikacji. „Założenie” wskazuje przyjętą interpretację wymagającą weryfikacji, a „pytanie” — nierozstrzygniętą kwestię. Wyniki wykonania i ograniczenia testów są zapisane osobno w [planie i raporcie testów](tests.md).

| ID | Wymaganie | Kryterium sprawdzenia | Źródło lub uzasadnienie | Status | Osoba |
|---|---|---|---|---|---|
| R1 | Użytkownik widzi w jednym miejscu prognozę PM10 oraz temperaturę, opady i wiatr dla Rzeszowa. | Dla zapisanej próbki z 12.11.2026 można wyświetlić 24 godziny pogody i przypisaną do nich jedną średnią dobową PM10. Szczegóły zawierają jednostki i oznaczenie „średnia dobowa” przy PM10. | Karta projektu, sekcje 6–7; sprawdzona próbka Lab 2 | potwierdzone | @maksym1144 |
| R2 | Użytkownik porównuje dane pogodowe i PM10 odnoszące się do tej samej lokalnej daty. | 11.11.2026 o 23:00 UTC zostaje przypisane do 12.11.2026 w Rzeszowie i otrzymuje PM10 dla tej daty. Wartość dobowa nie jest przedstawiana jako pomiar godzinowy. Sprawdzenie obejmuje też dobę zmiany czasu. | Różna rozdzielczość danych i format czasu w źródłach; założenie granicy doby PM10 | założenie | @kacperd02 |
| R3 | Użytkownik otrzymuje informację o braku danych lub niedostępności źródła i może rozpoznać wykorzystanie zapisanej kopii. | Brak daty PM10 lub `null` w wymaganym polu pogody nie daje oceny liczbowej dla tej godziny. Zero opadów pozwala na ocenę. Przy błędzie pobierania backend wykorzystuje dostępną kopię właściwego źródła i dnia oraz zwraca jej pochodzenie i czas pobrania; bez dostępnych danych przekazuje błąd lub informację o brakach. | Karta projektu, kryterium sukcesu i ryzyko niedostępności źródeł | potwierdzone | @korrnnel |
| R4 | Odbiorca projektu może ocenić historyczny związek pogody z PM10 oraz jakość oszacowań wykorzystanych w rekomendacji. | Raport analityczny wskazuje źródła, okres, liczbę obserwacji, kierunek zależności i parametry modelu oraz MAE na chronologicznie wydzielonym zbiorze testowym. Wynik można odtworzyć z zapisanych danych; raport opisuje ograniczenia próby. Nie jest wymagany osobny ekran analityczny w aplikacji. | Karta projektu, odpowiedzialność za moduł analityczny; eksperymenty Lab 4 i implementacja Lab 6 | potwierdzone | @Privot6 |
| R5 | Użytkownik otrzymuje ocenę warunków i rekomendację dla godzin z kompletnymi danymi oraz wskazanie godziny z najwyższą oceną. | Ocena mieści się w skali 0–100. Po zaokrągleniu 70–100 odpowiada „TRENUJ”, 40–69 „OGRANICZ”, a 0–39 „NIE TRENUJ” w interfejsie. Przypadki graniczne i różna pogoda przy tej samej dobowej wartości PM10 dają wyniki zgodne z udokumentowanym wzorem. Wybrana godzina ma najwyższą ocenę wśród godzin z kompletnymi danymi. | Karta projektu, sekcje 7–9; projektowe wagi, reguły rozmyte i progi | potwierdzone | @Privot6 |
| R6 | Użytkownik może wybrać dzień „Dzisiaj” lub „Jutro”, uruchomić sprawdzenie i rozwinąć szczegóły wybranej godziny. | Na Androidzie przycisk „Sprawdź” pobiera wyniki dla wybranego dnia. Dotknięcie karty pokazuje lub ukrywa PM10, temperaturę, wiatr i opady. Widoczne są stany ładowania, błędu i braku danych; etykiety oraz kolory rekomendacji są spójne. | Karta projektu, minimalna wersja i odpowiedzialność za aplikację mobilną | potwierdzone | @maksym1144 |
