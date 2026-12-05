# AeroRun — asystent wyboru godziny treningu

AeroRun to aplikacja mobilna na Androida w React Native, z backendem w Pythonie (FastAPI) i bazą SQLite. Łączy prognozę PM10 z prognozą pogody dla Rzeszowa, prezentuje godzinowe oceny warunków oraz pomaga wybrać godzinę treningu na świeżym powietrzu.

**Specjalność:** Analiza Danych Społeczno-gospodarczych

**Zespół:** Dawid Jopek, Kornel Łazowski, Maksym Łazowski, Kacper Dąbek

**Data opracowania:** 18.10.2026 r.

## Opis problemu

Osoby trenujące na zewnątrz w Rzeszowie muszą sprawdzać prognozę jakości powietrza i prognozę pogody w osobnych serwisach. Utrudnia to wybór dnia i godziny treningu z uwzględnieniem stężenia PM10, temperatury, opadów i wiatru.

## Dokumentacja projektu

- [Opis problemu i wymagania](docs/problem.md)
- [Źródła danych i sposób ich wykorzystania](docs/data.md)
- [Raport końcowy — Lab 8](docs/report.md)
- [Scenariusz demonstracji, stan próby i pytania — Lab 8](docs/presentation.md)
- [Instrukcja użytkownika](docs/user-guide.md)

## Cel i wartość rozwiązania

Aplikacja umożliwia sprawdzenie warunków na dzisiaj lub jutro w jednym miejscu. Wykorzystuje dobową prognozę PM10 opracowaną przez IOŚ-PIB oraz godzinową prognozę temperatury, wiatru i opadów z Open-Meteo. Ocena 0–100 łączy oszacowanie PM10 z rozmytą oceną pogody i jest prezentowana jako rekomendacja treningowa.

## Odbiorcy rozwiązania

* Osoby aktywne fizycznie na świeżym powietrzu w miastach (biegacze, rowerzyści, spacerowicze).
* Trenerzy grup biegowych.

## Struktura repozytorium i dokumentacja

* 📄 [Analiza problemu i wymagania (`docs/problem.md`)](./docs/problem.md)
* 📊 [Analiza źródeł danych i pomysł realizacji (`docs/data.md`)](./docs/data.md)
* 📁 [Rzeczywista próbka prognoz PM10 i pogody dla Rzeszowa (`data/raw/sample.json`)](./data/raw/sample.json)


```text
projekt-zespolu/
├── data/
│   └── raw/
│       └── sample.json
├── docs/
│   ├── problem.md
│   └── data.md
└── README.md
```

## LAB1 — określenie problemu i zakresu projektu

Opis problemu, odbiorcy, wymagania i zakres rozwiązania znajdują się w [docs/problem.md](docs/problem.md).

## LAB2 — analiza źródeł danych

Przeanalizowano źródła danych o jakości powietrza i pogodzie dla Rzeszowa oraz zapisano próbkę prognoz. [Opis źródeł i plan pozyskania danych](docs/data.md) oraz [próbka JSON](data/raw/sample.json).

## LAB3 — przygotowanie i kontrola danych

Lab 3 przetwarza zapisaną w Lab 2 próbkę prognoz dla Rzeszowa. Wynik zawiera jedną dobową średnią PM10 i listę godzin pogody dla każdej daty lokalnej.

### Uruchomienie w Pythonie 3.10+

W katalogu głównym projektu uruchom poniższe polecenia. Zależność `tzdata` dostarcza reguły czasu dla `Europe/Warsaw` na systemach bez bazy IANA, m.in. Windows. Właściwe przetwarzanie używa zapisanej próbki i działa bez połączenia z API.

```bash
python -m pip install -r requirements.txt
python scripts/prepare_forecast.py
```

Wejściem jest [data/raw/sample.json](./data/raw/sample.json), a wynikiem [data/processed/sample-clean.json](./data/processed/sample-clean.json). Skrypt uruchamia kontrole przed zapisem. Próbę z celowo powtórzoną godziną można wykonać poniższym poleceniem. Oczekiwany jest komunikat o duplikacie, kod wyjścia 1 i brak nowego pliku.

```bash
python scripts/prepare_forecast.py --source data/test/forecast-duplicate.json --output data/test/forecast-rejected.json
```

[Plan pozyskania](./docs/data.md#plan-pozyskania-danych-w-lab-3), [słownik danych](./docs/data-dictionary.md) i [kontrole oraz odtworzenie wyniku](./docs/processing.md).

## LAB4 — porównanie metod analitycznych

Porównanie metod wykonuje `scripts/compare_scoring_methods.py`: zestawia
sztywną metodę progową z używaną w aplikacji średnią ważoną z elementami
logiki rozmytej. Punktem odniesienia są opinie ekspertów.

### Środowisko

Polecenia uruchamiaj w PowerShellu z katalogu głównego projektu. Jeśli nie masz jeszcze `.venv`, utwórz je za pomocą zainstalowanego Pythona 3.12.

```powershell
py -3.12 -m venv .venv
```

Jeśli środowisko projektu wymaga instalacji zależności, uruchom:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-lab4.txt
```

Jeżeli w `.venv` brakuje pip, najpierw uruchom `.\.venv\Scripts\python.exe -m ensurepip`. Dokładne wersje użyte na Windows z Pythonem 3.12.14 są w `requirements-lab4-lock.txt`.

### Porównanie metod punktacji treningowej

Skrypt `scripts/compare_scoring_methods.py` porównuje dwie metody oceny
warunków treningowych w skali 0–100:

- **Metoda progowa (sztywna)** — przyznaje za każdy parametr pogody 0 albo
  100 punktów. Korzystne warunki to temperatura 0–30°C, wiatr ≤20 km/h
  i opad <2 mm.
- **Metoda aplikacji — średnia ważona z elementami logiki rozmytej** —
  korzysta bezpośrednio z `backend.model.training_score`. Wagi wynoszą:
  PM10 35%, temperatura 25%, wiatr 25%, opady 15%. Ocena pogody wykorzystuje
  płynne stopnie przynależności i pary reguł Sugeno zerowego rzędu
  (warunki korzystne → 100 pkt, niekorzystne → 0 pkt).

Obie metody mają te same wagi, liniową punktację PM10 i ograniczenie wyniku
do maksymalnie 39 pkt przy dobowym PM10 ≥112,5 µg/m³ lub opadzie ≥4 mm.
Różnią się sposobem oceny pogody: sztywnymi progami albo rozmytymi
stopniami przynależności.

**Punktem odniesienia są opinie ekspertów**, zapisane jako `reference_score`
w [pliku scenariuszy](./data/processed/lab4_scoring_scenarios.csv)
z oznaczeniem `reference_source=expert_opinion`. Zestaw zawiera 24 syntetyczne
scenariusze warunków treningowych. Dla każdej metody skrypt oblicza MAE,
czyli średni błąd bezwzględny względem ocen ekspertów w punktach 0–100.
Niższe MAE oznacza większą zgodność z opiniami ekspertów na tym zestawie.

#### Uruchomienie porównania

W PowerShellu przejdź do katalogu projektu `ProjektInformatyczny`
(zawierającego ten README). Przygotuj `.venv` i zależności zgodnie z sekcją
**Środowisko** powyżej, a następnie uruchom:

```powershell
.\.venv\Scripts\python.exe scripts/compare_scoring_methods.py
```

Skrypt działa na zapisanym CSV, bez pobierania danych z API. Obie metody
otrzymują to samo założone godzinowe PM10; porównanie dotyczy wyłącznie
punktacji. Konsola pokazuje MAE obu
metod i informację, czy przewaga aplikacji wynosi co najmniej 2 pkt w obu
próbach.

Wyniki są zapisywane (przy kolejnym uruchomieniu nadpisywane) w
`results/lab4/scoring/`:

- `comparison.csv` — MAE obu metod i liczba scenariuszy;
- `observations.csv` — oceny ekspertów, wyniki obu metod i błędy dla każdego scenariusza;
- `run.json` — parametry, źródła ocen i podsumowanie porównania.

Podkatalog `sensitivity/` zawiera te same trzy pliki dla próby wrażliwości,
w której próg korzystnego wiatru metody progowej zmieniono z 20 na 15 km/h.
Parametry aplikacji i oceny ekspertów pozostają takie same.

Aby wskazać własny CSV lub zapisać wyniki w osobnym katalogu:

```powershell
.\.venv\Scripts\python.exe scripts/compare_scoring_methods.py --input data/processed/lab4_scoring_scenarios.csv --output results/lab4/scoring_reproduced
```

Opcjonalna kontrola poprawności obliczeń:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_scoring_comparison.py" -v
```

Wynik opisuje zgodność z opiniami ekspertów dla tych 24 scenariuszy.
[Plan, parametry i wyniki eksperymentu](./docs/experiment_scoring.md).

## LAB5 — projekt techniczny aplikacji

[Projekt techniczny](./docs/architecture.md) opisuje aplikację mobilną w React Native. Po naciśnięciu **Sprawdź** aplikacja pobiera dane z publicznych API, sprawdza je i wyświetla warunki dla wskazanego dnia. Lokalna baza SQLite zachowuje ostatni poprawnie pobrany zestaw. [Zadania implementacyjne](./docs/issues/lab5-implementation.md) określają zakres prac i kryteria odbioru.

## LAB6 — uruchomienie aplikacji Android

Potrzebne są Python 3.11–3.13 z SQLite ≥3.37, Node.js 22, Android Studio z Android SDK 35, narzędziami platform-tools, JDK 17 lub zgodnym JBR oraz działającym emulatorem. Gradle pobiera zależności podczas pierwszego budowania. Aplikacja używa jednego lokalnego backendu FastAPI. Klucze API nie są potrzebne.

W PowerShell, z katalogu głównego projektu:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-lab6.txt
# Ustawienie lokalnego MVP: 
$env:AERORUN_PM10_UNVERIFIED_TLS="1"
.\.venv\Scripts\python -m uvicorn backend.main:app --host 127.0.0.1 --port 8765
```

W Android Studio uruchom urządzenie z Device Manager. Projekt natywny znajduje się w `mobile/android`. W drugim terminalu:

```powershell
cd mobile
$env:ANDROID_HOME="$env:LOCALAPPDATA\Android\Sdk"
$env:JAVA_HOME="C:\Program Files\Android\Android Studio\jbr"
$env:EXPO_PUBLIC_API_URL="http://10.0.2.2:8765"
npm.cmd ci
npm.cmd run android
```

Na fizycznym telefonie z debugowaniem USB wykonaj `adb reverse tcp:8765 tcp:8765` i `adb reverse tcp:8081 tcp:8081`, ustaw `EXPO_PUBLIC_API_URL=http://127.0.0.1:8765` i uruchom ponownie Metro. Przy uruchamianiu z przycisku Run w Android Studio uruchom Metro przez `npm.cmd start` w katalogu mobile z tą samą konfiguracją. Domyślny adres bez zmiennej to `http://10.0.2.2:8000`. Zmienna `AERORUN_DB` pozwala wskazać istniejący plik SQLite.

Wybierz DZISIAJ lub JUTRO i naciśnij SPRAWDŹ. Karta godziny pokazuje score i zalecenie. Dotknięcie rozwija lub zwija prognozowaną średnią dobową PM10 oraz godzinową temperaturę, wiatr i opady. Zielony oznacza TRENUJ, żółty OGRANICZ, czerwony NIE TRENUJ, a szary brak danych. FastAPI uwzględnia dobową prognozę PM10, temperaturę, wiatr i opad. Łączy estymację Ridge (35%) z rozmytą oceną temperatury (25%), wiatru (25%) i opadów (15%). Lokalnie odpowiedź można sprawdzić w [FastAPI Swagger UI](http://127.0.0.1:8765/docs).

Pełny zestaw testów obejmuje wcześniejsze laboratoria. Z katalogu głównego:

```powershell
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m unittest discover -v -s tests
```

[Model, integracja, wyniki i odbiór LAB6](docs/implementation.md) · [Postęp prac](IMPLEMENTATION_PROGRESS.md)

## LAB7 — testy kompletności danych i wydajności

Lab 7 obejmuje dwa testy korzystające z rzeczywistych API dla dzisiejszego
dnia w strefie `Europe/Warsaw`: `completeness_lab7.py` sprawdza kompletność
pobranych danych, a `measure_lab7.py` mierzy czas ich pobrania i przetworzenia.

### Instalacja środowiska

Potrzebne są Python 3.12 z SQLite ≥3.37 oraz dostęp do internetu.
W PowerShellu, z katalogu `ProjektInformatyczny` zawierającego ten README:

```powershell
py -3.12 -m venv .venv-lab7
.\.venv-lab7\Scripts\python.exe -m pip install -r requirements-lab7-lock.txt
$env:PYTHONUTF8="1"
```

Polecenia poniżej używają interpretera środowiska bez jego aktywowania.
Zależności backendu i obu testów są w `requirements-lab7-lock.txt`.

### Uruchomienie aplikacji

Uruchom backend w tym samym katalogu:

```powershell
$env:AERORUN_PM10_UNVERIFIED_TLS="1"
.\.venv-lab7\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8765
```

Backend można sprawdzić w [Swagger UI](http://127.0.0.1:8765/docs).

Do uruchomienia aplikacji Android potrzebne są Node.js 22, Android Studio
z Android SDK 35, platform-tools, JDK 17 lub zgodny JBR oraz emulator.
Uruchom emulator w Device Manager, a w drugim terminalu, z katalogu projektu:

```powershell
cd mobile
$env:ANDROID_HOME="$env:LOCALAPPDATA\Android\Sdk"
$env:JAVA_HOME="C:\Program Files\Android\Android Studio\jbr"
$env:EXPO_PUBLIC_API_URL="http://10.0.2.2:8765"
npm.cmd ci
npm.cmd run android
```

W aplikacji wybierz DZISIAJ lub JUTRO i naciśnij SPRAWDŹ.
Konfigurację fizycznego telefonu opisuje sekcja LAB6.

### Test kompletności danych — `completeness_lab7.py`

W osobnym terminalu, z katalogu projektu, uruchom:

```powershell
.\.venv-lab7\Scripts\python.exe scripts/completeness_lab7.py
```

Test sam przygotowuje model, nową bazę `completeness.sqlite3` w katalogu
tymczasowym oraz klienta HTTP z timeoutem 15 s. Test wywołuje `check()` dla
dzisiejszej daty i zapisuje pełną odpowiedź w
`results/lab7/completeness.json`.

Sprawdza obecność i wartości różne od `None` pól `date`, `hours`,
`pm10_daily_mean`, `best`, `origin` i `warnings`, zgodność daty, dokładnie
24 rekordy godzinowe, średnie PM10, niepustą rekomendację najlepszej godziny
oraz informację o źródle danych.

- `PASS` — kompletne dane bez ostrzeżeń;
- `WARNING` — dane kompletne, ale odpowiedź zawiera ostrzeżenia;
- `FAIL` — wykryte braki lub nieprawidłowości.

Status należy odczytać z konsoli: ten skrypt nie ustawia osobnego kodu
wyjścia dla wypisanego `WARNING` lub `FAIL`. Po zakończeniu zamyka klienta
HTTP i usuwa katalog tymczasowy. Kontrola dokładnie 24 godzin może zgłosić
`FAIL` w dniu zmiany czasu, który ma 23 lub 25 godzin.

### Test czasu pobrania i przetwarzania — `measure_lab7.py`

Z katalogu projektu uruchom:

```powershell
.\.venv-lab7\Scripts\python.exe scripts/measure_lab7.py
```

Test mierzy czas całego `check()`: pobrania danych z obu API, walidacji,
predykcji, wyznaczenia rekomendacji i zapisu do SQLite. Importuje konfigurację
z `completeness_lab7.py`, współdzieląc model, tymczasową bazę, stan i klienta
HTTP. Wykonuje jedno wywołanie rozgrzewkowe, a następnie 5 pomiarów za pomocą
`perf_counter()`, z ponownym użyciem połączeń HTTP. Trening modelu i rozgrzewka
nie wchodzą do mierzonego czasu.

Każda próba musi zwrócić aktualną datę, liczbę godzin zgodną z
`timestamps(day)`, wszystkie wartości z `FIELDS` i rekomendację `best`.
Oba źródła (`ios_pib_pm10`, `open_meteo`) muszą mieć `origin="network"`.
Wyjątek `HTTPException`, odczyt z pamięci podręcznej, niekompletne dane lub
jakiekolwiek ostrzeżenia oznaczają błąd próby.

| Status | Kryterium |
|---|---|
| `PASS` | Wszystkie próby poprawne i mediana czasu <2,0 s. |
| `WARNING` | Wszystkie próby poprawne i mediana ≥2,0 s oraz <5,0 s. |
| `FAIL` | Błąd w dowolnej próbie lub mediana ≥5,0 s. |

Wyniki poszczególnych prób trafiają do `results/lab7/timing.csv`.
Podsumowanie w `results/lab7/timing-summary.json` zawiera status, medianę,
minimum, maksimum oraz informacje o systemie, procesorze i wersji Pythona.
Skrypt zamyka klienta HTTP, usuwa katalog tymczasowy i kończy się kodem
`0` dla `PASS` lub `1` dla `WARNING` i `FAIL`.

Oba testy wywołują kod backendu bezpośrednio, więc nie wymagają uruchomionego
serwera ani emulatora. Wynik zależy od dostępności API, danych dla bieżącego
dnia i połączenia internetowego. Kolejne uruchomienia nadpisują raporty;
przed ponownym testem zachowaj poprzednie wyniki, jeśli mają służyć do porównania.

[Wyniki testów](results/lab7/) · [Instrukcja użytkownika](docs/user-guide.md)
