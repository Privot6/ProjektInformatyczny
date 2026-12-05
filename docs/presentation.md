# Scenariusz prezentacji i wynik próby

## Demonstracja

### Wersja i wejście

Punkt odniesienia dokumentacji: `7444cf7dc177258ba5f2939dcd74e02a90bb4fe1` plus dokumentacja Lab 8. Brak taga i potwierdzenia odtworzenia obecnego kodu. Przed wystąpieniem należy sprawdzić uruchamianą wersję i zapisać commit/tag oraz wynik weryfikacji. Nie przedstawiać historycznego M08 jako wyniku obecnego commita.

Główny pokaz używa rzeczywistego interfejsu AeroRun dla Rzeszowa, parametru `today` lub `tomorrow` i prognoz dostępnych w czasie pokazu. Wyniku liczbowego nie należy ustalać z góry: źródła i daty się zmieniają. Do awaryjnego omówienia służą wyłącznie publiczne dane środowiskowe, bez karty projektu i danych prywatnych.

### Uruchomienie i poprawny przypadek

1. Przygotować backend i Androida według [README — Lab 6](../README.md#lab6--uruchomienie-aplikacji-android), ze środowiskiem Python 3.12 i zależnościami projektu. Uruchomić backend z katalogu głównego:

   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8765
   ```

2. Przy działającym emulatorze w drugim terminalu uruchomić aplikację:

   ```powershell
   cd mobile
   $env:EXPO_PUBLIC_API_URL="http://10.0.2.2:8765"
   npm.cmd run android
   ```

3. Na slajdzie 5 przejść do Androida. Wybrać DZISIAJ i nacisnąć SPRAWDŹ. Pokazać moment pobierania i pojawienie się kart.
4. Porównać dwie godziny i rozwinąć szczegóły karty. Odczytać punktację i etykietę oraz PM10 [µg/m³], temperaturę [°C], wiatr [km/h], opady [mm]. Wyjaśnić, że PM10 na karcie jest średnią dobową; model szacuje godzinową wartość do punktacji. Telefon nie wyróżnia automatycznie `best`.
5. Zmienić dzień na JUTRO; sprawdzić usunięcie starego wyniku i ponownie nacisnąć SPRAWDŹ. Gdy nie ma kompletu danych, pokazać BRAK DANYCH zamiast traktować brak jako zero.
6. W [Swagger UI](http://127.0.0.1:8765/docs) wywołać `GET /forecast/today`. Pokazać datę, `best`, `origin`, `retrieved_at_utc` i `warnings`, których ekran telefonu nie prezentuje w pełni. Wyjaśnić, czy źródłem jest sieć czy cache, oraz że najwyższa ocena może dotyczyć godziny już minionej.

Oczekiwany wynik: lista godzin wybranej lokalnej doby, punktacja i zalecenia dla kompletnych danych, a dla niekompletnych `score: null`. Normalna doba ma 24 godziny, doba zmiany czasu 23 lub 25. Dokładne wartości pochodzą z aktualnej odpowiedzi, nie z archiwalnego slajdu.

### Przypadek błędny

Przy działającym backendzie otworzyć w przeglądarce adres:

```text
http://127.0.0.1:8765/forecast/invalid
```

Oczekiwany wynik: HTTP 422 i opis błędu walidacji parametru dnia; obsługiwane są tylko `today` i `tomorrow`. Wyjaśnić, że odrzucono żądanie, a nie obliczono prognozę równą zero. Otworzyć [historyczny dowód M12](../results/lab7/M12-http-422.json), aby wskazać odpowiadający przypadek z Lab 7. Bieżące wykonanie należy sprawdzić przed pokazem.

### Wariant awaryjny

Jeżeli API, backend lub emulator nie działa, jawnie przerwać pokaz na żywo. Powiedzieć: „To archiwalny wynik wcześniejszej próby, nie działająca teraz aplikacja”. Otworzyć lokalnie [M08.json](../results/lab7/M08.json): 12.11.2026, 24 godziny, PM10 31,59 µg/m³, best 22:00 / 97 pkt. Pokazać [M12](../results/lab7/M12-http-422.json) jako zapis historycznej reakcji na błąd.

Próbę wykonano według [manifestu](../results/lab7/manifest.json) na bazie `bd22946619a49ec0738e123c7222c40f6fc5305e` z roboczymi zmianami Lab 7. Nie ma potwierdzenia, że zapis pochodzi z obecnego commita; ten wariant pozwala omówić historyczny rezultat, ale nie zastępuje wymaganej demonstracji sprawdzonej wersji. Przed docelowym pokazem potrzebny jest lokalny zapis wyniku dokładnie tej wersji, która zostanie oznaczona do prezentacji.

## Próba

| Pole wymagane przez Lab 8 | Stan |
|---|---|
| Sprawdzana wersja i środowisko | Przegląd dokumentacji na Windows, commit `7444cf7dc177258ba5f2939dcd74e02a90bb4fe1`; aplikacji nie uruchomiono. Polecenia `python` i `py` wskazują niedziałające aliasy WindowsApps. |
| Zmierzony czas | Nie zmierzono; próba z obserwatorem nie została przeprowadzona. Limit wymaga uzgodnienia z prowadzącym. |
| Niezrozumiały fragment | Brak obserwacji słuchacza. Punkt wymagający wyjaśnienia w scenariuszu: średnia dobowa PM10 na karcie a godzinowa estymacja używana przez model. |
| Pytanie wymagające lepszego dowodu | Czy obecny commit odtwarza historyczny M08? Brakuje nowego wykonania i odbioru obecnej wersji. |
| Wprowadzona poprawka materiałów | W tekście slajdów odróżniono dane dobowe od estymacji godzinowej oraz oznaczono M08 jako historyczny wynik, zamiast sugerować bieżącą prognozę. To poprawka z przeglądu dokumentacji, nie uwaga z próby wystąpienia. |
| Wynik ponownego sprawdzenia | Opisy w raporcie, scenariuszu i tekście slajdów stosują to samo rozróżnienie. Efekt dla zrozumienia przez słuchacza i czas wystąpienia pozostają niesprawdzone. |


## Pytania po prezentacji

Poniżej przygotowano odpowiedzi do ćwiczenia. Nie są zapisem odbytej dyskusji.

| Pytanie | Odpowiedź lub brakujący dowód |
|---|---|
| Dlaczego te dane? | PM10 i pogoda odpowiadają decyzji o godzinie treningu. Dobowa prognoza i jedna lokalizacja nie opisują każdej trasy; [dane](./data.md). |
| Dlaczego metoda aplikacji zamiast bazy? | Na tych samych 24 scenariuszach MAE 1,9583 wobec 6,8750 pkt, przewaga utrzymuje się we wrażliwości; [CSV](../results/lab7/scoring/comparison.csv). |
| Jak sprawdzono poprawność i co może zawieść? | M01–M13 obejmują walidację, punktację, cache i zapis; M14/M15 nie wykonano. Ostrzeżenia na ekranie pozostają brakiem; [testy](./tests.md). |
| Jaki był kompromis architektoniczny? | SQLite daje transakcje bez osobnego serwera bazy, ale cache jest przy backendzie i nie zapewnia pracy telefonu bez FastAPI; [ADR](./decisions/001-storage.md). |
| Jak koszt, prywatność i utrzymanie wpływają na zastosowanie? | Nie mierzono kosztów. Próbka środowiskowa nie zawiera danych osobowych; trzeba zachować atrybucję źródeł i sprawdzić warunki użycia. Utrzymanie obejmuje backend, schemat i dostępność API; [dane](./data.md). |
| Co przygotowała każda osoba? | Rezultaty i konkretne commity zestawiono w [rozdziale 8 raportu](./report.md#8-wkład-zespołu-i-źródła); niezależny odbiór niepotwierdzony. |
| Co trzeba sprawdzić przed wdrożeniem? | Świeżość i ostrzeżenia na telefonie, odtworzenie aktualnej wersji, poprawna weryfikacja TLS oraz niezależna ocena wielosezonowa; [ograniczenia](./report.md#7-ograniczenia-i-kierunki-rozwoju). |

Po rzeczywistej prezentacji zapisać zadane pytania, dowód odpowiedzi lub brak, uzgodnione zadanie i osobę odpowiedzialną. Obecnie brak pytań z odbytej prezentacji i uzgodnionych nowych zadań. Istniejące odpowiedzialności odbioru: Kornel — Android, Dawid — niezależne odtworzenie; [zapis Lab 6–7](./implementation.md).
