# Projekt techniczny i architektura rozwiązania

## 1. Granice systemu i podział odpowiedzialności

- Użytkownik, systemy lub źródła zewnętrzne oraz moduły własnego rozwiązania:

| Element                                   | Odpowiedzialność                                                                                                                  |
| ----------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| Użytkownik                                | Wybiera DZISIAJ lub JUTRO, naciska SPRAWDŹ i porównuje godziny treningu w Rzeszowie.                                              |
| React Native — `mobile/App.js`            | Wysyła żądanie do FastAPI, obsługuje pobieranie i błędy połączenia, wyświetla karty godzin oraz szczegóły.                        |
| FastAPI — `backend/main.py`               | Ustala datę w `Europe/Warsaw`, odczytuje cache, łączy źródła, zleca zapis i obliczenia oraz zwraca odpowiedź JSON.                |
| Pobieranie — `backend/sources.py`         | Pobiera równolegle przez wywołania z backendu średnią dobową PM10 IOŚ-PIB i godzinową pogodę Open-Meteo; obsługuje `Retry-After`. |
| Walidacja — `scripts/prepare_forecast.py` | Sprawdza format, jednostki, skończoność i zakresy liczb oraz przypisuje pogodę do dat lokalnych.                                  |
| Obliczenia — `backend/model.py`           | Trenuje Ridge przy starcie procesu, szacuje godzinowe PM10, oblicza score funkcją `training_score` i wybiera `best`.              |
| SQLite — `backend/storage.py`             | Przechowuje dane dnia i godziny oraz czasy pobrania źródeł na komputerze backendu; zapewnia transakcyjny zapis i odczyt cache.    |
| IOŚ-PIB                                   | Zewnętrzne API dostarczające średnią dobową PM10 dla Rzeszowa, TERYT 1863.                                                        |
| Open-Meteo                                | Zewnętrzne API dostarczające temperaturę, wiatr i opady godzinowe dla współrzędnych 50.0413, 21.999.                              |

Telefon komunikuje się z FastAPI przez HTTP; połączenia HTTPS ze źródłami
wykonuje backend. Średnia dobowa PM10 jest wspólna dla godzin dnia.
W [eksperymencie](experiment.md) porównano punktację aplikacji z bazą progową
względem opinii ekspertów. Ridge dostarcza wejście do score w aplikacji,
ale nie jest wariantem tego porównania.

Wymienione moduły są zaimplementowane. Do wykonania pozostaje wyświetlanie
na telefonie daty odpowiedzi, czasów źródeł i ostrzeżeń; odpowiada za to obszar
interfejsu. Kryterium odbioru to widoczna informacja o świeżości i brakach
danych. [Podział zadań](issues/lab5-implementation.md) i
[otwarte zadania odbioru](issues/lab7-review.md) określają odpowiedzialność.

## 2. Główny przypadek użycia

- Tabela opisu operacji (cel i wymaganie z Lab 2, wejście, warunek rozpoczęcia, przebieg, wynik, zachowanie przy błędzie, kryterium odbioru):

| Element                 | Sprawdź warunki na trening                                                                                                                                                                                                                                                                                             |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Cel i wymaganie         | Porównanie godzin treningu w Rzeszowie na podstawie PM10, pogody i score; [R1, R2, R3 i R5](problem.md#wymagania).                                                                                                                                                                                                     |
| Wejście                 | Wybór DZISIAJ lub JUTRO, przekazywany jako `today` lub `tomorrow`, i naciśnięcie SPRAWDŹ.                                                                                                                                                                                                                              |
| Warunek rozpoczęcia     | Uruchomione FastAPI i Android, dostęp telefonu do backendu oraz brak trwającego pobierania w interfejsie. Backend ma dostęp do źródeł albo ich zapisu dla wybranego dnia.                                                                                                                                              |
| Przebieg                | Ekran usuwa poprzedni wynik i blokuje sterowanie. Backend ustala datę, odczytuje cache, pobiera i waliduje źródła, zestawia godziny, zapisuje dostępne dane, oblicza score i zwraca JSON. Ekran wyświetla karty i odblokowuje sterowanie.                                                                              |
| Wynik                   | Lista godzin z wynikiem 0–100 i zaleceniem. Szczegóły karty zawierają średnią dobową PM10 oraz godzinową temperaturę, wiatr i opady z jednostkami. API zwraca także najlepszą godzinę i metadane źródeł.                                                                                                               |
| Brak danych             | Niekompletna godzina ma `score: null` i etykietę BRAK DANYCH. Brak średniej dobowej PM10 uniemożliwia ocenę całego dnia. Zero opadów pozostaje poprawną wartością.                                                                                                                                                     |
| Zachowanie przy błędzie | Błąd źródła uruchamia odczyt jego danych z cache dla tego dnia. Bez obu źródeł i ich zapisu API zwraca HTTP 503. Błąd zapisu wycofuje transakcję i dodaje ostrzeżenie do odpowiedzi. Błąd połączenia telefonu lub przekroczenie 40 s daje komunikat i możliwość ponowienia.                                            |
| Kryterium odbioru       | Dla odtworzonych odpowiedzi próbki z 12.11.2026: 24 godziny, średnia dobowa PM10 31,59 µg/m³, `best` o 22:00 z 97 pkt. Dla 14.11 bez PM10: brak score. Awaria sieci po zapisie pozwala odczytać cache, a błąd transakcji zachowuje poprzednie rekordy. Po nowym żądaniu ekran nie pokazuje starego wyniku jako nowego. |

## 3. Przebieg operacji i przepływ danych

- Diagram sekwencji UML (ze ścieżką poprawną i błędną) oraz schemat przepływu danych:

```mermaid
sequenceDiagram
    actor U as Użytkownik
    participant A as React Native
    participant F as FastAPI
    participant P as IOŚ-PIB
    participant W as Open-Meteo
    participant B as SQLite backendu
    participant M as Model i punktacja
    U->>A: Wybiera dzień i naciska SPRAWDŹ
    A->>A: Czyści wynik i blokuje sterowanie
    A->>F: GET /forecast/today lub /forecast/tomorrow
    F->>F: Ustala datę Europe/Warsaw
    F->>B: Odczytuje dane i czasy źródeł dla dnia
    B-->>F: Cache lub brak zapisu
    par Średnia dobowa PM10
        F->>P: GET PM10 dla TERYT 1863
        P-->>F: JSON lub błąd
    and Pogoda godzinowa
        F->>W: GET pogody dla zakresu UTC
        W-->>F: JSON lub błąd
    end
    F->>F: Waliduje odpowiedzi
    opt Błąd źródła lub aktywne Retry-After
        F->>F: Używa cache źródła, jeśli dostępny
    end
    alt Brak obu źródeł i ich cache
        F-->>A: HTTP 503 i detail
        A-->>U: Komunikat błędu
    else Dostępna odpowiedź co najmniej jednego źródła
        F->>F: Zestawia godziny, braki jako null
        opt Co najmniej jedno źródło z sieci
            F->>B: Zapis danych i metadanych w transakcji
            alt Zapis poprawny
                B-->>F: Zatwierdzenie
            else Błąd SQLite
                B-->>F: Wycofanie transakcji
                F->>F: Dodaje ostrzeżenie do warnings
            end
        end
        F->>M: evaluate dla godzin dnia
        M-->>F: Score kompletnych godzin i best
        F-->>A: HTTP 200 i JSON
        A-->>U: Karty godzin, ewentualnie informacja o cache
    end
    A->>A: Odblokowuje sterowanie
```

Błąd odczytu SQLite powoduje ostrzeżenie i próbę pobrania danych z sieci.
Podczas `Retry-After` backend pomija żądanie danego źródła.
Przerwanie połączenia z telefonem obsługuje interfejs komunikatem błędu.

```mermaid
flowchart LR
    U["DZISIAJ/JUTRO i SPRAWDŹ"] --> A["React Native"]
    A -->|"GET /forecast/{day}"| F["FastAPI: data lokalna"]
    P["IOŚ-PIB"] -->|"JSON: data i średnia dobowa PM10"| V["Pobranie i walidacja"]
    W["Open-Meteo"] -->|"JSON: godziny UTC i pogoda"| V
    F --> V
    B[("SQLite backendu")] -->|"Cache dnia i źródła przy błędzie"| J["Zestawienie godzin"]
    V -->|"Dostępne dane źródeł"| J
    J -->|"Dane wejściowe i czasy pobrania"| B
    J -->|"Kompletne wiersze"| M["Ridge i training_score"]
    M -->|"Score i best"| R["Odpowiedź JSON"]
    J -->|"Braki i metadane źródeł"| R
    R --> A
    A --> K["Karty godzin i szczegóły"]
```

Zapis jest wykonywany, gdy co najmniej jedno źródło dostarczyło odpowiedź
z sieci. API przekazuje czas pobrania w `retrieved_at_utc`; ekran pokazuje
informację o użyciu cache, ale nie wyświetla tych czasów ani `warnings`.

## 4. Specyfikacja interfejsu między modułami

- Nazwy i typy wejść, jednostki, zwracany wynik oraz sposób sygnalizowania i obsługi błędów (funkcja, endpoint API lub operacja zapisu):

| Element                  | Ustalenie                                                                                                                                                                          |
| ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Operacja                 | `GET /forecast/{day}`, odpowiedź `application/json`; obsługa w `backend/main.py`.                                                                                                  |
| Wejście                  | `day: Literal["today", "tomorrow"]`. Brak ciała żądania. Datę kalendarzową ustala backend w `Europe/Warsaw`.                                                                       |
| Sukces                   | HTTP 200 z obiektem dnia opisanym poniżej; odpowiedź może zawierać niekompletne godziny.                                                                                           |
| Niepoprawne dane         | HTTP 422 dla innej wartości `day`, szczegóły walidacji w `detail`.                                                                                                                 |
| Niedostępne źródła       | HTTP 503 z `detail: "Źródła są niedostępne. Brak zapisu dla tego dnia."`, gdy brak danych obu źródeł i ich cache.                                                                  |
| Błąd pojedynczego źródła | Ostrzeżenie w `warnings`, dane z cache tego źródła i dnia, jeśli dostępne; w przeciwnym razie brakujące pola mają `null`.                                                          |
| Błąd zapisu              | Odpowiedź zachowuje dostępne dane i zawiera ostrzeżenie. Transakcja jest wycofywana, bez automatycznego ponowienia zapisu.                                                         |
| Ponowienie               | Ponowne naciśnięcie SPRAWDŹ wysyła żądanie. Zapis zastępuje dane tej samej daty, nie tworzy duplikatów godzin. Blokada w FastAPI szereguje operacje sprawdzenia w obrębie procesu. |

| Pole odpowiedzi           | Typ i znaczenie                                                                                            |
| ------------------------- | ---------------------------------------------------------------------------------------------------------- |
| `date`                    | `string`, lokalna data `YYYY-MM-DD`.                                                                       |
| `pm10_daily_mean`         | `number \| null`, średnia dobowa PM10 w µg/m³.                                                             |
| `hours`                   | Tablica 23, 24 lub 25 wierszy w kolejności UTC.                                                            |
| `hours[].timestamp_utc`   | `integer`, sekundy od epoki Unix.                                                                          |
| `hours[].timestamp`       | `string`, lokalna data i godzina ISO 8601 z offsetem UTC.                                                  |
| `hours[].pm10_daily_mean` | `number \| null`, ta sama średnia dobowa PM10 dla każdej godziny dnia.                                     |
| `hours[].temperature_2m`  | `number \| null`, temperatura w °C, od −90 do 60.                                                          |
| `hours[].wind_speed_10m`  | `number \| null`, nieujemna prędkość wiatru w km/h.                                                        |
| `hours[].precipitation`   | `number \| null`, nieujemne opady w mm.                                                                    |
| `hours[].score`           | `integer \| null`, punktacja 0–100; brak przy niekompletnym wejściu.                                       |
| `hours[].message`         | `string \| null`: TRENUJ, OGRANICZ lub ZOSTAŃ W DOMU; ostatni komunikat ekran przedstawia jako NIE TRENUJ. |
| `best`                    | Obiekt wiersza z najwyższym score lub `null`; przy remisie najwcześniejsza godzina.                        |
| `origin`                  | Obiekt z dostępnymi źródłami `ios_pib_pm10` i `open_meteo`, każde o wartości `network` lub `cache`.        |
| `retrieved_at_utc`        | Obiekt czasów pobrania źródeł jako ciągów ISO 8601 w UTC.                                                  |
| `warnings`                | Tablica ciągów opisujących błędy źródeł, odczytu lub zapisu.                                               |
| `pm10_notice`             | `string \| null`, informacja o braku średniej dobowej PM10 dla dnia.                                       |

Poprawna odpowiedź źródła bez wartości dla wybranej daty pozostawia braki;
nie uruchamia zastępowania ich z cache. Niekompletne dane nie są zamieniane
na zerową punktację.

## 5. Model danych i odnośnik do decyzji ADR

- Model logiczny i fizyczny (diagram ERD i definicje tabel albo schemat plików) oraz link do decyzji w docs/decisions/:

Dzień zawiera jedną średnią dobową PM10 oraz godziny pogody. Każda godzina
należy do jednej daty lokalnej i jest identyfikowana znacznikiem UTC.
Czas pobrania jest zapisywany osobno dla pary dzień–źródło; dodatkowo
`source_capture` przechowuje czas ostatniego zapisu danego źródła.

```mermaid
erDiagram
    FORECAST_DAY ||--o{ FORECAST_HOUR : zawiera
    FORECAST_DAY ||--o{ DAY_CAPTURE : ma
    FORECAST_DAY {
        TEXT local_date PK
        REAL pm10_daily_mean
        INTEGER missing_weather_hours
    }
    FORECAST_HOUR {
        INTEGER timestamp_utc PK
        TEXT local_date FK
        REAL temperature_2m
        REAL precipitation
        REAL wind_speed_10m
        REAL pm10
    }
    DAY_CAPTURE {
        TEXT local_date PK, FK
        TEXT source PK
        TEXT retrieved_at_utc
    }
    SOURCE_CAPTURE {
        TEXT source PK
        TEXT retrieved_at_utc
    }
```

| Tabela           | Rekord, klucze i ograniczenia                                                                                                                                                                                                                                                                                      |
| ---------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `forecast_day`   | Jeden dzień; PK `local_date`. `pm10_daily_mean ≥ 0` lub NULL; `missing_weather_hours` to liczba godzin bez kompletu pogody, od 0 do 25.                                                                                                                                                                            |
| `forecast_hour`  | Jedna godzina; PK `timestamp_utc`, podzielny przez 3600; FK `local_date → forecast_day.local_date`. Temperatura od −90 do 60°C, wiatr i opady nieujemne; braki dopuszczają NULL. Indeks `forecast_hour_by_date(local_date, timestamp_utc)`. Kolumna `pm10` jest w schemacie, ale operacja zapisu jej nie wypełnia. |
| `day_capture`    | Jeden czas pobrania dla pary `(local_date, source)`, będącej PK. FK daty do `forecast_day`; źródło i czas są wymagane.                                                                                                                                                                                             |
| `source_capture` | Jeden czas dla źródła; PK `source`, ograniczony do `ios_pib_pm10` lub `open_meteo`; wymagany `retrieved_at_utc`. Brak klucza obcego do `day_capture`.                                                                                                                                                              |

Fizyczny zapis to SQLite w pliku `aerorun.sqlite3` przy backendzie,
z możliwością wskazania ścieżki przez `AERORUN_DB`.
[Definicje tabel](lab5/schema.sql) są uzupełniane przez
`initialize` w [backend/storage.py](../backend/storage.py) o kolumnę
`forecast_hour.pm10` oraz tabelę `day_capture`. Tabele są typu STRICT,
a połączenie włącza `PRAGMA foreign_keys=ON`.

Transakcja obejmuje zapis dnia, wymianę jego godzin i zapis metadanych źródeł.
Wyjątek SQLite wycofuje całość. Score nie jest utrwalany; backend oblicza
go ponownie z danych wejściowych. Klucze daty i czasu zapobiegają tworzeniu
kolejnych rekordów tej samej godziny przy ponowieniu.

Decyzja o SQLite, alternatywa JSON i konsekwencje:
[ADR-001 — Zapis danych w SQLite przy backendzie](decisions/001-storage.md).
