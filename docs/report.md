# Raport końcowy projektu

## 1. Problem i użytkownik

AeroRun pomaga osobom aktywnym na świeżym powietrzu w Rzeszowie wybrać godzinę treningu. Łączy prognozę PM10 i pogodę oraz przedstawia ocenę 0–100 i etykietę TRENUJ, OGRANICZ albo NIE TRENUJ. Użytkownik porównuje godziny i podejmuje decyzję samodzielnie. Sprawdzane wymagania R1–R5 określa [opis problemu](./problem.md).

## 2. Zakres wykonany

Zaimplementowano wybór DZISIAJ/JUTRO w React Native, endpoint FastAPI, pobieranie i walidację prognoz, punktację godzin i transakcyjny zapis SQLite przy backendzie. Główny przepływ to wybór dnia → SPRAWDŹ → pobranie danych → obliczenia → karty godzin. Szczegóły: [realizacja](./implementation.md), [kod backendu](../backend/main.py), [ekran Androida](../mobile/App.js).

Nie wykonano wyboru miasta, trasy i dowolnej daty. Ekran nie prezentuje wszystkich ostrzeżeń ani czasu pobrania źródeł.

## 3. Dane

Źródła to dobowa prognoza PM10 IOŚ-PIB dla Rzeszowa (TERYT 1863), godzinowa pogoda Open-Meteo. Jednostką obserwacji jest doba dla prognozy PM10 i godzina dla pogody lub pomiaru stacyjnego. Jednostki: PM10 w µg/m³, temperatura w °C, wiatr w km/h i opady w mm. Łączenie następuje według daty lokalnej Europe/Warsaw.

[Próbka prognoz](../data/raw/sample.json) pobrana 11.11.2026 zawiera 3 dobowe PM10 i 168 godzin pogody. Po konwersji czasu wynik obejmuje 8 dat lokalnych, z niepełnymi dobami krańcowymi i pięcioma datami bez PM10. Walidacja wykrywa duplikaty, niewłaściwe jednostki i wartości poza zakresem; braki nie są zamieniane na zera. Dowody: [wynik przetwarzania](../results/lab7/prepared.json), [opis przetwarzania](./processing.md), [słownik](./data-dictionary.md).

Prognoza dobowa nie jest pomiarem godzinowym ani informacją o konkretnej trasie. Krótki okres i jedna stacja ograniczają reprezentatywność. Punktację porównano na [24 syntetycznych scenariuszach z ocenami ekspertów](../data/processed/lab4_scoring_scenarios.csv), a nie na wynikach rzeczywistych treningów.

Zapisane próbki są publicznymi danymi środowiskowymi bez danych osobowych. Według [ustaleń o źródłach](./data.md) Open-Meteo wymaga atrybucji CC BY 4.0, a dla endpointu IOŚ-PIB nie wskazano odrębnej licencji.

## 4. Metoda i architektura

Backend oblicza ocenę warunków funkcją `training_score`: PM10 35%, temperatura 25%, wiatr 25%, opady 15%. Ocena pogody używa płynnych funkcji przynależności i reguł Sugeno. Dobowe PM10 ≥112,5 µg/m³ lub opad ≥4 mm ogranicza wynik do 39 pkt.

Wariant bazowy punktacji używa sztywnych progów pogody. Obie metody dostają identyczne założone PM10, wagi i ograniczenia. Porównanie ocenia wyłącznie punktację, bez pobierania danych. Wybrano metodę aplikacji ze względu na niższe MAE względem ocen ekspertów w obu wariantach próby. [Protokół i parametry](./experiment.md), [implementacja](../backend/model.py), [skrypt porównania](../scripts/compare_scoring_methods.py).

Przepływ prowadzi z Androida przez FastAPI do źródeł, obliczeń i SQLite. [Architektura i diagramy](./architecture.md) oraz [ADR-001](./decisions/001-storage.md) uzasadniają SQLite zamiast pliku JSON: transakcje, klucze obce i odczyt po dacie bez osobnego serwera bazy. Kompromis: cache działa przy backendzie, więc telefon nadal wymaga połączenia z FastAPI.

## 5. Wyniki i ocena

### Trzy najważniejsze stwierdzenia

| Stwierdzenie | Dowód i warunki | Granica wnioskowania |
|---|---|---|
| Punktacja aplikacji jest bliższa ocenom ekspertów niż baza progowa. | Na tych samych 24 syntetycznych scenariuszach MAE wynosi 1,9583 wobec 6,8750 pkt; po zmianie progu wiatru bazy z 20 na 15 km/h: 1,9583 wobec 6,7083 pkt. Wagi 35/25/25/15%, identyczne PM10. [Lab 4](../results/lab4/scoring/comparison.csv), [Lab 7](../results/lab7/scoring/comparison.csv), [wrażliwość](../results/lab7/scoring/sensitivity/comparison.csv), [wyniki jednostkowe](../results/lab7/scoring/observations.csv). | To zgodność z ocenami ekspertów na tej próbce. |
| Backend potrafi połączyć dane, wyliczyć punktację i wybrać najlepszą godzinę. | Historyczny M08 dla 12.11.2026, odtworzone odpowiedzi z zapisanej próbki: 24 godziny, PM10 31,59 µg/m³, best 22:00 / 97 pkt, bez ostrzeżeń. [Odpowiedź M08](../results/lab7/M08.json), [dziennik wykonania](../results/lab7/manual-log.txt). Wersję historyczną opisuje [manifest](../results/lab7/manifest.json). | Nie jest to prognoza bieżącego dnia, test aktualnych API ani odbiór Androida. |
| Nieudany zapis transakcji zachowuje poprzednie dane. | Historyczny M11: wymuszony błąd INSERT w osobnej bazie, porównanie 24 rekordów i metadanych przed/po. [Stan bazy](../results/lab7/M11-storage.json), [odpowiedź z ostrzeżeniem](../results/lab7/M11.json). | Nie sprawdzono wszystkich awarii bazy; ekran telefonu nie pokazuje ostrzeżenia o zapisie. |

Najważniejszy wniosek: zachowanie punktacji aplikacji do dalszej oceny jest uzasadnione dla 24 scenariuszy. Przewaga MAE to 4,9167 pkt w próbie głównej i 4,7500 pkt we wrażliwości, powyżej przyjętych 2 pkt.

Dodatkowo [ocena składowej PM10](../results/lab7/quality-summary.json) dla 24 godzin 13.11.2026 i treningu na 28 godzinach podaje MAE 6,8094 µg/m³ wobec 22,7867 µg/m³ dla prognozy dobowej. Cel to pomiar stacji 16344 w t+1 h.

### Statusy wymagań z Lab 7

| Wymaganie | Status | Dowód i ograniczenie |
|---|---|---|
| R1 — PM10 i pogoda z jednostkami w jednym miejscu | niesprawdzone | M01 i M08 potwierdzają dane backendu; M14, odbiór telefonu, niewykonany. |
| R2 — wspólna data lokalna | spełnione | M02, M07, M08; sprawdzone północ i doby 23/25 godzin. |
| R3 — komunikaty o brakach i błędach | niespełnione | M04, M09–M12 potwierdzają backend; ekran nie pokazuje wszystkich ostrzeżeń i czasu cache. |
| R4 — historyczna siła i kierunek zależności | spełnione | Status z Lab 7 odnosi się do protokołu historycznego, korelacji +0,399/−0,132/−0,391 i parametrów modelu. Historyczne pliki Lab 4 usunięto; pozostało [odtworzenie w Lab 7](../results/lab7/pm10-daily/run.json). Brak widoku analitycznego w Androidzie. |
| R5 — rekomendacja i porównanie godzin | niesprawdzone | M05, M06, M08, M13 potwierdzają reguły backendu; odbiór kart Androida i użyteczność niepotwierdzone. |


### Rozbieżności dowodów

[Surowe czasy](../results/lab7/timing.csv) i [podsumowanie](../results/lab7/timing-summary.json) dają medianę 0,0102900 s, minimum 0,0094666 s i maksimum 0,0108580 s przy 5 próbach po rozgrzewce, Python 3.13.2, Windows, Intel64 Family 6 Model 141. Opis zakresu wskazuje odtworzone HTTP, 24 godziny, bez rzeczywistej sieci i treningu. Nie jest to czas odpowiedzi telefonu ani aktualnych API.

`tests.md` podaje inne czasy (mediana 0,01027160 s) i środowisko. Obecny `scripts/measure_lab7.py` wykonuje pobrania z rzeczywistych API, więc nie odtwarza zakresu zachowanego raportu. Manifest Lab 7 nie odpowiada obecnym plikom `compare_scoring_methods.py`, `measure_lab7.py`, `quality_lab7.py`, a `manual_lab7.py` już nie istnieje. Nie używamy tych zapisów jako dowodu ponownego sprawdzenia obecnego wydania. [completeness.json](../results/lab7/completeness.json) opisuje osobne pobranie z 30.11.2026: 24 godziny, PM10 38,1 µg/m³, best 13:00 / 78 pkt; nie należy łączyć go z M08.

## 6. Użycie i odtworzenie

Stan repozytorium wykorzystany do opracowania raportu: commit `7444cf7dc177258ba5f2939dcd74e02a90bb4fe1` plus zmiany dokumentacji Lab 8. W chwili przygotowania dokumentów nie było tagów. Historyczny manifest identyfikuje bazę `bd22946619a49ec0738e123c7222c40f6fc5305e` z roboczymi zmianami Lab 7; nie jest to identyfikator obecnej wersji.

[README](../README.md#lab6--uruchomienie-aplikacji-android) zawiera instalację i polecenia uruchomienia backendu oraz Androida, a [instrukcja użytkownika](./user-guide.md) opisuje wejście, wynik i błędy. Zalecane środowisko backendu: Python 3.12 i [lock zależności](../requirements-lab7-lock.txt); Android: Node.js 22, SDK 35, JDK 17 i emulator.


## 7. Ograniczenia i kierunki rozwoju

Nie potwierdzono skuteczności rekomendacji u użytkowników, wpływu na zdrowie ani obniżenia kosztów. Cache nie zapewnia pracy telefonu bez backendu.

Najbliższy krok to wyświetlenie na telefonie daty, czasu źródeł i ostrzeżeń oraz odbiór Androida (LAB7-02). Następnie niezależne odtworzenie i recenzja (LAB7-03), a przed zastosowaniem praktycznym wielosezonowa i niezależna ocena użyteczności (LAB7-04).

### Audyt gotowości

| Etap | Stan i wpływ braku |
|---|---|
| Lab 1 | Problem opisano w problem.md. Nie potwierdzono zgodności z prywatną kartą; karta projektu nadal znajduje się w repozytorium. Przed publicznym przekazaniem trzeba rozwiązać ten brak bez publikowania jej kopii w raporcie. |
| Lab 2–3 | Źródła, słownik, próbka i skrypt istnieją; ograniczenia praw użycia opisano w data.md. |
| Lab 4 | Wyniki punktacji są dostępne; historyczne metadane experiment_scoring.md mają rozbieżność opisaną w tests.md. Aktualną interpretację zawiera experiment.md. |
| Lab 5 | Architektura i ADR odpowiadają podziałowi Android–FastAPI–SQLite; brakujące pola UI jawnie opisano. |
| Lab 6 | Kod przepływu istnieje, zachowano historyczne wyniki; brak nowego uruchomienia obecnego commita. |
| Lab 7 | Zachowano statusy i otwarte zadania; rozbieżne wersje pomiarów uniemożliwiają uznanie ich za odbiór obecnego wydania. Nie ma potwierdzonego wyniku CI; lokalne polecenie z README: `python -m unittest discover -v -s tests`. |
| Wydanie | Brak taga i niezależnego odtworzenia, więc gotowość wydania niepotwierdzona. |
| Lab 8 | Raport, scenariusz i tekst slajdów przygotowane; próba z obserwatorem, wystąpienie, eksport slajdów i sprawdzenie dostępu bez logowania pozostają niewykonane. Gotowej prezentacji nie tworzono zgodnie z zakresem zlecenia. |

## 8. Wkład zespołu i źródła

Wkład opisano przez istniejące rezultaty i historię osiągalną z commita bazowego raportu; przypisanie zadania nie jest dowodem odbioru jego działania.

| Osoba | Rezultat | Dowód w historii repozytorium |
|---|---|---|
| Dawid | Decyzja o SQLite i przegląd spójności | [ADR-001](./decisions/001-storage.md), commit [ded3acf](https://github.com/Privot6/ProjektInformatyczny/commit/ded3acf). |
| Kornel | Kod warstwy zapisu i dokumentacja uruchomienia | [storage.py](../backend/storage.py), commit [93aabe0](https://github.com/Privot6/ProjektInformatyczny/commit/93aabe0); README, commit [7444cf7](https://github.com/Privot6/ProjektInformatyczny/commit/7444cf7). Obszar diagramów wskazuje [podział prac](./issues/lab5-implementation.md); dokładne autorstwo sekcji wymaga potwierdzenia przeglądem. |
| Maksym | Kontrakt interfejsu i kod ekranu Androida | [kontrakt](./lab5/contracts.md), commit [75c47fd](https://github.com/Privot6/ProjektInformatyczny/commit/75c47fd); [ekran](../mobile/App.js), commit [ccd16c6](https://github.com/Privot6/ProjektInformatyczny/commit/ccd16c6). |
| Kacper | Aktualizacja opisu architektury i decyzji o zapisie | [architektura](./architecture.md), [ADR-001](./decisions/001-storage.md), commit [6915504](https://github.com/Privot6/ProjektInformatyczny/commit/6915504). Model danych i SQLite były jego obszarem według podziału Lab 5; ten commit dokumentuje decyzję, nie autorstwo kodu storage.py. |

Brakuje niezależnego potwierdzenia odbioru wkładu oraz adresu PR z recenzją Lab 8. Nie przypisano nikomu niewykonanej próby ani nowych pomiarów.

Źródła danych i materiałów, według zapisanej dokumentacji projektu:

- IOŚ-PIB, „Prognoza PM10 dla Rzeszowa”, [endpoint](https://api.prognozy.ios.edu.pl/v1/PM10/1863/). Data pobrania próbki: 11.11.2026; [metadane](../data/raw/sample.json).
- Open-Meteo, „Weather Forecast API”, [dokumentacja](https://open-meteo.com/en/docs). Data pobrania próbki: 11.11.2026; licencja danych według data.md: CC BY 4.0, wymagane podanie źródła i zmian.
- GIOŚ, „API portalu Jakość Powietrza — dane archiwalne”, [adres użytego źródła i suma próbki](../data/raw/lab6/sources.json), [dokumentacja API](https://powietrze.gios.gov.pl/pjp/content/api). Data pobrania zapisana w metadanych: 15.11.2026.
- Zespół AeroRun, „Scenariusze oceny warunków treningowych”, [CSV](../data/processed/lab4_scoring_scenarios.csv), [pochodzenie ocen](./issues/lab7-reference-provenance.md). Zestaw 24 scenariuszy, oceny ekspertów oznaczone `expert_opinion`.

Nie wykonywano ponownego dostępu do źródeł internetowych w Lab 8. Wykorzystano własny kod repozytorium i istniejące dokumenty; nie dodano zewnętrznych fragmentów kodu. Wsparcie AI: OpenAI Codex.