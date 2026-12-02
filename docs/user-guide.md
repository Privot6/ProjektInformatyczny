# Instrukcja użytkownika

## 1. Wymagane dane wejściowe

AeroRun pokazuje ocenę warunków do treningu w Rzeszowie. Aplikacja nie ma
wyboru miasta ani trasy. Na telefonie wybierz DZISIAJ albo JUTRO i naciśnij
SPRAWDŹ, aby pobrać dane. Backend musi działać według sekcji uruchomienia
Androida w [README](../README.md).
Telefon/emulator potrzebuje połączenia z backendem, a backend z dostawcami
prognoz lub wcześniejszego zapisu wybranego dnia.

Użytkownik nie wpisuje wartości ręcznie. Aplikacja korzysta z:

- **Średniego dobowego stężenia PM10** w µg/m³ (`pm10_daily_mean`). Jest to
  jedna wartość dla całej doby, powtarzana na każdej karcie godziny pod nazwą
  **PM10 · średnia dobowa**. Źródłem jest API prognoz IOŚ-PIB dla Rzeszowa;
  wartość opisuje przewidywaną średnią dobową, a nie bieżący pomiar.
- **Godzinowej prognozy pogody** z Open-Meteo: temperatury w °C, wiatru
  w km/h i opadów w mm. Te wartości mogą się zmieniać między godzinami.

Backend przyjmuje nieujemne PM10, opady i wiatr oraz temperaturę od −90 do 60°C.
Zero opadów oznacza brak opadu; brak danych nie oznacza zera. Czas jest lokalny,
Europe/Warsaw. Doby zmiany czasu mają 23 albo 25 godzin.

Wariant offline do ćwiczenia bez telefonu używa kopii publicznej próbki JSON:
metadane Rzeszów/1863, `ios_pib_pm10` z datami `YYYYMMDD`, `open_meteo`
z jednostkami i równoległymi tablicami czasu UTC oraz trzech pól pogody.
Nie wprowadzaj własnych danych do `data/raw/`; pracuj w katalogu wynikowym.

## 2. Wykonanie operacji krok po kroku

1. Uruchom backend i aplikację Android zgodnie z README.
2. Wybierz DZISIAJ lub JUTRO i naciśnij SPRAWDŹ. W czasie pobierania przycisk
   pokazuje Pobieranie…; ponowne sprawdzenie oraz zmiana dnia są nieaktywne.
3. Przewijaj listę godzin i porównuj wyniki 0–100 oraz etykiety. Lista obejmuje
   całą wybraną dobę, również godziny, które już minęły.
4. Dotknij karty godziny, aby rozwinąć średnią dobową PM10 oraz temperaturę,
   wiatr i opady dla tej godziny. Ponowne dotknięcie zwija szczegóły.
   Rozwinięcie innej karty zamyka poprzednią.
5. Zmiana dnia usuwa poprzedni wynik; naciśnij ponownie SPRAWDŹ, aby pobrać
   dane dla nowego dnia. Ponowne naciśnięcie SPRAWDŹ również usuwa poprzednie
   wyniki na czas pobierania. Dane nie odświeżają się automatycznie.

Bez telefonu możesz przećwiczyć przygotowanie danych z katalogu projektu:

```powershell
$env:PYTHONUTF8="1"
New-Item -ItemType Directory -Force results/lab7/user-run | Out-Null
Copy-Item data/raw/sample.json results/lab7/user-run/sample.json
.\.venv-lab7\Scripts\python.exe scripts/prepare_forecast.py --source results/lab7/user-run/sample.json --output results/lab7/user-run/prepared.json
Get-Content -Encoding utf8 results/lab7/user-run/prepared.json
```

Oczekuj 8 dat, 168 godzin pogody i 3 wartości PM10. W dniu 12.11.2026 są
24 godziny i PM10=31,59 µg/m³. Ten wariant pokazuje integrację danych,
ale nie oblicza punktacji i nie pokazuje kart telefonu.
To archiwalna data, nie prognoza na bieżący dzień.

## 3. Interpretacja wyniku

| Wynik | Etykieta na telefonie | Kolor |
|---|---|---|
| 70–100 | TRENUJ | Zielony |
| 40–69 | OGRANICZ | Żółty |
| 0–39 | NIE TRENUJ | Czerwony |
| — | BRAK DANYCH | Szary |

OGRANICZ oznacza zalecenie ograniczenia wysiłku. NIE TRENUJ jest odpowiednikiem
`ZOSTAŃ W DOMU` w API. Większy wynik oznacza korzystniejszą ocenę według reguł
projektu.

Średnia dobowa PM10 jest wejściem modelu Ridge razem z pogodą dla danej godziny.
Model szacuje godzinowe PM10 na potrzeby punktacji. Score łączy ocenę tego
oszacowania (35%) z oceną temperatury (25%), wiatru (25%) i opadów (15%).
Dlatego wyniki godzin mogą się różnić mimo tej samej średniej dobowej PM10.
W szczegółach karty wyświetlana jest średnia dobowa, a nie oszacowanie modelu
ani pomiar stężenia w konkretnej godzinie lub na Twojej trasie.

Przy średniej dobowej PM10 co najmniej 112,5 µg/m³ lub opadach co najmniej
4 mm wynik jest ograniczany do najwyżej 39 pkt, czyli NIE TRENUJ.

Ocena godziny wymaga kompletu czterech wartości: średniej dobowej PM10,
temperatury, wiatru i opadów. Brak dowolnej z nich oznacza BRAK DANYCH i kreskę
zamiast punktacji. Pozostałe dostępne wartości nadal można odczytać po
rozwinięciu karty. Brak średniej dobowej PM10 uniemożliwia ocenę całej doby.
Telefon nie wyróżnia automatycznie najlepszej godziny; porównaj karty,
uwzględniając, że najwyższy wynik może dotyczyć godziny, która już minęła.


## 4. Komunikaty błędów i sposób postępowania

| Komunikat / sytuacja | Co zrobić |
|---|---|
| BRAK DANYCH, kreska zamiast score | Nie traktuj wyniku jako 0; spróbuj innej godziny/dnia lub ponów później. |
| Brak połączenia z FastAPI. Sprawdź adres backendu i ponów próbę. | Sprawdź uruchomienie backendu, adres i przekierowanie USB z README; ponów SPRAWDŹ. Ten komunikat pojawia się też po przekroczeniu 40 sekund oczekiwania. |
| Źródła są niedostępne. Brak zapisu dla tego dnia. | Oba źródła zawiodły, a cache nie ma tego dnia; ponów później. API zwraca 503. |
| Dane zapisane wcześniej | Co najmniej jedno źródło korzysta z wcześniejszego zapisu dla wybranego dnia. Wynik może łączyć dane zapisane i świeżo pobrane. Ekran nie pokazuje czasu pobrania; można sprawdzić `retrieved_at_utc` w Swaggerze. Ponów SPRAWDŹ później. |
| HTTP 422 w Swaggerze | Użyj dokładnie `/forecast/today` lub `/forecast/tomorrow`; dowolna data w URL nie jest obsługiwana. |
| Powtórzony timestamp / niepoprawna wartość / brak wspólnej daty w CLI | Popraw kopię wejścia; wynik nie jest zapisywany po błędzie walidacji. |
| `'metadata'` w komunikacie CLI | Plik jest pusty lub nie ma wymaganego schematu; użyj kopii sample.json. |
| Błąd kodowania konsoli Windows | Ustaw `$env:PYTHONUTF8="1"` i ponów polecenie. |

API zwraca również `warnings` o nieudanym pobraniu/zapisie i `pm10_notice`.
Obecny ekran telefonu ich nie wyświetla; to [otwarte zadanie](issues/lab7-review.md).
Przy błędzie zapisu backend nadal może zwrócić świeży wynik, ale nie gwarantuje
jego późniejszej dostępności bez dostępu do źródeł. Zapis znajduje się w bazie
backendu, więc telefon nadal musi mieć z nim połączenie. Niedostępność jednego
źródła bez zapisu zastępczego może dać listę kart BRAK DANYCH zamiast błędu
całego żądania.
