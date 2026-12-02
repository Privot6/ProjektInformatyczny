# Realizacja głównego przepływu (MVP)

## 1. Zakres i powiązana dokumentacja

- Przypadek użycia: UC-01 — sprawdzenie warunków do treningu w Rzeszowie na dzisiaj lub jutro, opisane w [docs/architecture.md](architecture.md).
- Dane wejściowe i słownik: średnia dobowa PM10 z IOŚ-PIB oraz godzinowa temperatura, wiatr i opady z Open-Meteo; [docs/data.md](data.md) i [docs/data-dictionary.md](data-dictionary.md).
- Wybrana metoda: ważona punktacja z płynną oceną pogody i elementami Sugeno, zaimplementowana w `backend.model.training_score`. W [docs/experiment.md](experiment.md) porównano ją z bazą progową za pomocą `scripts/compare_scoring_methods.py`. Obie metody dostają identyczne PM10; miarą jest MAE w punktach score.

## 2. Uruchomienie głównego przepływu

- Polecenie uruchomienia: po przygotowaniu środowiska zgodnie z [README](../README.md), z katalogu głównego projektu uruchomić backend:

  ```powershell
  .\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8765
  ```

  W drugim terminalu, przy działającym emulatorze Androida:

  ```powershell
  cd mobile
  $env:EXPO_PUBLIC_API_URL="http://10.0.2.2:8765"
  npm.cmd run android
  ```

  W aplikacji wybrać DZISIAJ lub JUTRO i nacisnąć SPRAWDŹ. Operację backendu można też wywołać z osobnego terminala:

  ```powershell
  Invoke-RestMethod -Uri "http://127.0.0.1:8765/forecast/today" | ConvertTo-Json -Depth 6
  ```

- Wymagane wejście (ścieżka / parametry): parametr `today` lub `tomorrow`; średnia dobowa PM10 i godzinowa pogoda dla wybranej daty, pobierane z API lub odczytywane z cache. Przy starcie model korzysta z `data/raw/sample.json`, `data/raw/lab6/gios.json` i `data/raw/lab6/sources.json`. Baza jest inicjalizowana na podstawie `docs/lab5/schema.sql`.
- Oczekiwane wyjście (plik / tabela / odpowiedź API): JSON zawierający datę, średnią dobową PM10, listę godzin z pogodą, score 0–100 i zaleceniem, najlepszą godzinę oraz metadane źródeł i ostrzeżenia. Android pokazuje karty godzin; w szczegółach każdej karty PM10 jest tą samą średnią dobową. Dane wejściowe są zapisywane transakcyjnie w `aerorun.sqlite3`, w tabelach `forecast_day` i `forecast_hour`, a czasy pobrania w `day_capture` i `source_capture`. Brak kompletu danych oznacza brak score.

## 3. Wynik integracji i podział prac

- Sprawdzona wersja (commit / PR) i osoba weryfikująca: commit bazowy `bd22946619a49ec0738e123c7222c40f6fc5305e` wraz ze zmianami roboczymi identyfikowanymi sumami SHA-256 w [manifeście](../results/lab7/manifest.json). Weryfikację 21.11.2026 wykonał agent Codex; niezależny odbiór przez członka zespołu nie jest potwierdzony.

  Dla odtworzonych odpowiedzi źródeł z próbki `data/raw/sample.json` i daty 12.11.2026 uzyskano 24 godziny, średnią dobową PM10 31,59 µg/m³ oraz najlepszy wynik 97 pkt o 22:00, bez ostrzeżeń ([wynik integracji](../results/lab7/M08.json)). Po awarii źródeł odczytano dane z cache ([wynik](../results/lab7/M09-cache.json)). Brak PM10 dał brak punktacji ([wynik](../results/lab7/M10-missing.json)), a błąd zapisu pozostawił poprzednie rekordy ([stan bazy](../results/lab7/M11-storage.json)). Nieobsługiwany parametr dnia dał HTTP 422 ([wynik](../results/lab7/M12-http-422.json)).

- Zrealizowane moduły i przypisane zadania (Issues / PR): pobieranie i walidacja danych, model Ridge i punktacja, endpoint FastAPI, ekran Android oraz zapis SQLite. Odpowiedzialność za obszary określa [podział zadań](issues/lab5-implementation.md). Poniższe kryteria określają odbiór prac, a nie potwierdzenie ich wykonania przez daną osobę.

| Zadanie                                   | Mierzalny rezultat                                                                                                                                          | Sposób sprawdzenia                                                                                                                                      |
| ----------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Wczytanie i kontrola danych               | `backend/sources.py` i `scripts/prepare_forecast.py` przekazują jedną średnią dobową PM10 oraz godzinową pogodę dla wybranej daty.                          | Dla próbki 12.11.2026: 24 godziny i PM10 31,59 µg/m³; ujemna wartość jest odrzucana, a brak danych pozostaje brakiem.                                   |
| Wykorzystanie wybranej metody w programie | `backend.model.training_score` oblicza score metodą ocenioną w `experiment.md`; skrypt porównania importuje tę samą funkcję.                                | Dla S04 wynik aplikacji 81 pkt i bazy 94 pkt; na 24 scenariuszach MAE aplikacji 1,9583 pkt, bazy 6,8750 pkt, a po zmianie progu wiatru bazy 6,7083 pkt. |
| Interfejs i eksport                       | `mobile/App.js` wyświetla karty godzin po wybraniu DZISIAJ lub JUTRO i naciśnięciu SPRAWDŹ. Szczegóły zawierają średnią dobową PM10 i pogodę z jednostkami. | Uruchomienie obu dni na Androidzie, rozwinięcie kart, przerwanie połączenia i ponowienie; po błędzie poprzedni wynik nie jest pokazywany jako nowy.     |
| Zapis danych                              | `backend/storage.py` zapisuje dane dnia i metadane źródeł w jednej transakcji oraz odczytuje cache.                                                         | Porównanie danych przed zapisem i po odczycie; wymuszenie błędu INSERT w osobnej bazie i potwierdzenie zachowania poprzednich rekordów.                 |
| Integracja i dokumentacja                 | Pełny przepływ w `backend/main.py` daje wynik z danych źródłowych, a README pozwala uruchomić backend i Androida.                                           | Uruchomienie całości przez osobę inną niż autor integracji, sprawdzenie poprawnego i błędnego przypadku oraz zapis wyniku po scaleniu.                  |

Adresy Issues/PR potwierdzające wkład poszczególnych osób, niezależny przegląd
i sprawdzenie po scaleniu nie są wskazane w dokumentacji; pozostają do uzupełnienia.

## 4. Znane ograniczenia i otwarte zadania

- Czego obecna wersja jeszcze nie obsługuje: wyboru miasta, trasy i dowolnej daty. Ekran nie wyświetla ostrzeżeń API ani czasu pobrania źródeł. Cache wymaga połączenia telefonu z backendem. Model jest oparty na krótkiej próbce z jednej stacji, a skuteczność zaleceń treningowych nie została oceniona u użytkowników.
- Przypadki wymagające dalszego sprawdzenia: odbiór Androida — wybór obu dni, rozwijanie kart, awaria połączenia i ponowienie (Kornel); niezależne uruchomienie na drugim komputerze (Dawid); potwierdzenie wkładu osób przez Issues/PR i uruchomienia po scaleniu (cały zespół). Przypadki M14 i M15 mają status NOT RUN w [raporcie testów](tests.md). Szczegóły zadań zawiera [przegląd](issues/lab7-review.md).

## 5. Ocena usprawnienia implementacji

- Sprawdzony fragment i powód jego wyboru: użycie `training_score` w [scripts/compare_scoring_methods.py](../scripts/compare_scoring_methods.py). Kopiowanie wzoru aplikacji do eksperymentu mogłoby prowadzić do oceny innej punktacji niż używana przez użytkownika.
- Zmiana i porównanie przed/po albo uzasadnienie pozostawienia obecnej wersji: skrypt importuje `training_score` bezpośrednio z `backend/model.py`; istnieje jedna implementacja punktacji aplikacji, używana w obu miejscach. Pozostawiono ten sposób współdzielenia kodu. Wynik eksperymentu wspiera zachowanie punktacji aplikacji: MAE 1,9583 pkt wobec 6,8750 pkt bazy oraz 6,7083 pkt bazy w próbie wrażliwości. Ocena dotyczy zgodności z opiniami ekspertów, nie błędu prognozowania PM10 ani szybkości programu.
- Próbka, warunki sprawdzenia i potwierdzenie poprawności wyniku: 24 scenariusze z `data/processed/lab4_scoring_scenarios.csv`, wspólne założone PM10, te same wagi i ograniczenia końcowego score, bez treningu Ridge i pobierania danych z API. Ponowne wykonanie funkcji odczytu i oceny oraz punktacji wyodrębnionych z kodu dało zgodność wszystkich wyników i błędów z CSV w obu próbach. S04 daje 81 pkt dla aplikacji i 94 pkt dla bazy; sumy błędów to odpowiednio 47 i 165 pkt, a po zmianie progu wiatru bazy 47 i 161 pkt. Warunki kontroli i ograniczenie pełnego uruchomienia opisano w [experiment.md](experiment.md). Walidacja skryptu odrzuca m.in. brak pól, powtórzone identyfikatory i ujemne PM10; jej reguły pozostają bez zmian.
