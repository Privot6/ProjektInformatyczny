# Porównanie metod i wynik eksperymentu

## 1. Pytanie badawcze i wymaganie projektu

- Pytanie oraz powiązane wymaganie z docs/problem.md: czy punktacja ważona z płynną oceną pogody stosowana w AeroRun daje mniejszy błąd względem ocen wzorcowych pochodzących z opinii ekspertów niż prosta punktacja progowa? Porównanie dotyczy [R5](problem.md#wymagania): oceny warunków treningowych w skali 0–100. Procedurą jest [scripts/compare_scoring_methods.py](../scripts/compare_scoring_methods.py). Porównywane są sposoby obliczania score; PM10 jest wspólnym wejściem obu metod.

## 2. Literatura i uzasadnienie wyboru metody

- Tabela sprawdzonych źródeł (autor, tytuł, rok, link/DOI, wykorzystany wniosek, ograniczenie):

| Źródło: autor lub instytucja, tytuł, rok i link/DOI | Metoda lub wniosek przydatny w projekcie | Założenie albo ograniczenie | Co wykorzystano? |
|---|---|---|---|
| MathWorks, *Mamdani and Sugeno Fuzzy Inference Systems*, dokumentacja R2026b, 2026, [link](https://www.mathworks.com/help/fuzzy/types-of-fuzzy-inference-systems.html) | Sugeno wykorzystuje stałe lub liniowe wyjścia reguł i agregację ważoną; Mamdani agreguje zbiory rozmyte i wymaga wyostrzenia. | Źródło opisuje mechanizm, nie wyznacza wag i progów dla treningu. | Interpretację części pogodowej jako par reguł Sugeno zerowego rzędu z konsekwencjami 100 i 0 oraz uzasadnienie pominięcia Mamdaniego. |
| Zespół scikit-learn, *mean_absolute_error*, dokumentacja online, bez daty publikacji, odczyt 02.12.2026, [link](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.mean_absolute_error.html) | MAE mierzy średnią bezwzględną różnicę między wynikiem a wartością odniesienia; mniejszy wynik jest lepszy. | Jakość oceny zależy od wartości odniesienia; sama miara nie potwierdza ich wiarygodności. | MAE w punktach score, liczone dla tych samych przypadków obu metod. |

- Uzasadnienie wyboru metody oraz odrzucona alternatywa: płynne oceny pogody pozwalają stopniować pogorszenie warunków zamiast zmieniać cały składnik punktacji przy przekroczeniu jednego progu. Bazą jest prostsza reguła progowa. Mamdaniego pominięto, ponieważ wymagałby określenia wyjściowych zbiorów rozmytych i sposobu wyostrzenia, podczas gdy aplikacja ma już stałe konsekwencje reguł. Wagi i granice komfortu są założeniami projektu.

## 3. Warunki porównania

- Dane i wersja próbki, wariant bazowy, porównywana metoda, parametry, miara, kryterium praktyczne i próba wrażliwości:

| Element | Co należy ustalić? |
|---|---|
| Pytanie i wymaganie projektu | Wybór sposobu obliczania score dla rekomendacji R5: punktacja progowa czy punktacja aplikacji. |
| Dane | [data/processed/lab4_scoring_scenarios.csv](../data/processed/lab4_scoring_scenarios.csv), 24 scenariusze S01–S24; SHA-256: `0508e66b5bc607ed3a51c9c947f95062f17d245efc0a50c1906203d4043feae3`. Jeden wiersz oznacza hipotetyczną godzinę: średnią dobową PM10, założone godzinowe PM10, temperaturę, wiatr, opady i wzorcowy score będący opinią ekspertów. Pole `reference_source` ma wartość `expert_opinion`. |
| Wariant bazowy i metoda | Baza: `threshold_score` ze skryptu porównania, binarna ocena pogody. Metoda: `training_score` importowana z `backend/model.py`, płynna ocena pogody z elementami Sugeno. |
| Parametry i założenia | Wspólne wagi: powietrze 35%, temperatura 25%, wiatr 25%, opady 15%. Wspólne PM10 i ograniczenie score do 39 przy średniej dobowej PM10 ≥112,5 µg/m³ lub opadach ≥4 mm. Szczegóły reguł poniżej. |
| Miara i kierunek poprawy | MAE = suma wartości bezwzględnych różnic score i `reference_score` / 24, w punktach. Mniej oznacza większą zgodność z opiniami ekspertów. |
| Kryterium praktyczne | Spadek MAE aplikacji względem bazy o co najmniej 2 pkt w obu próbach, bez dodatkowych danych wejściowych. Próg jest założeniem projektu. |
| Warunki oceny | Identyczne 24 wiersze i oceny wzorcowe ekspertów dla obu metod. Brak treningu i podziału trening/test: porównywane są stałe reguły. Skrypt nie uruchamia Ridge ani API; `predicted_pm10` odczytuje z CSV. |
| Próba wrażliwości | Zmiana wyłącznie progu korzystnego wiatru bazy z 20 na 15 km/h. Reguły aplikacji i próbka pozostają takie same. |
| Odtworzenie | `python scripts/compare_scoring_methods.py` z katalogu projektu. Brak losowania. Wyniki główne w `results/lab4/scoring/`, próba wrażliwości w `results/lab4/scoring/sensitivity/`. |

W obu metodach składnik powietrza wynosi `A = max(0, 100 − 40 × p / 45)`,
gdzie `p` to nieujemne `predicted_pm10` z CSV. Średnia dobowa
`pm10_daily_mean` jest osobnym polem, używanym w warunku ograniczenia score.

Baza przyznaje pełne punkty pogodowe przy temperaturze 0–30°C, wietrze
≤20 km/h i opadach <2 mm; poza danym zakresem składnik wynosi zero:

```text
score_baza = round(0.35 × A + 25 × I(0 ≤ t ≤ 30)
                  + 25 × I(w ≤ limit_wiatru) + 15 × I(r < 2))
```

`I` ma wartość 1, gdy warunek jest spełniony, i 0 w przeciwnym przypadku.
Metoda aplikacji stosuje:

```text
clip(x) = min(1, max(0, x))
T = clip(min((t + 5) / 10, (35 - t) / 10))
W = clip((30 - w) / 20)
R = clip(1 - r / 4)
score_aplikacja = round(0.35 × A + 25 × T + 25 × W + 15 × R)
```

W obu wariantach ograniczenie sumy do najwyżej 39 pkt jest stosowane przed
`round`, jeśli średnia dobowa PM10 ≥112,5 µg/m³ lub opady ≥4 mm.
Temperatura `t` jest w °C, wiatr `w` w km/h, opady `r` w mm.

## 4. Wyniki i weryfikacja ręczna

- Tabela porównania wariantów (wariant bazowy, metoda, próba wrażliwości):

| Wariant i parametry | Dane lub scenariusz | Liczba przypadków / powtórzeń | Miara, jednostka i wynik | Koszt lub ograniczenie |
|---|---|---:|---|---|
| Bazowy: reguły progowe, wiatr ≤20 km/h | S01–S24, próba główna | 24 | MAE = 6,8750 pkt | Proste reguły; skokowe zmiany składników pogodowych. |
| Metoda: punktacja aplikacji, wagi 35/25/25/15% | S01–S24, próba główna | 24 | MAE = 1,9583 pkt | Więcej parametrów granic komfortu, wymagających uzasadnienia. |
| Próba wrażliwości: baza, wiatr ≤15 km/h | Te same S01–S24 | 24 | MAE = 6,7083 pkt | Zmieniony jeden próg bazy. |
| Próba wrażliwości: punktacja aplikacji bez zmian | Te same S01–S24 | 24 | MAE = 1,9583 pkt | Te same parametry i dane. |

Wyniki: [porównanie główne](../results/lab4/scoring/comparison.csv),
[obserwacje](../results/lab4/scoring/observations.csv),
[porównanie wrażliwości](../results/lab4/scoring/sensitivity/comparison.csv)
i [obserwacje wrażliwości](../results/lab4/scoring/sensitivity/observations.csv).

- Ręczne sprawdzenie co najmniej jednego wyniku jednostkowego i obliczenia miary:

  S04: średnia dobowa PM10 = 20 µg/m³, założone godzinowe PM10 = 20 µg/m³,
  temperatura 0°C, wiatr 5 km/h, opady 0 mm, wzorzec 80 pkt.
  Składnik powietrza: `0,35 × (100 − 40 × 20 / 45) = 28,7778`.
  Dla aplikacji `T = 0,5`, `W = 1`, `R = 1`, więc
  `round(28,7778 + 12,5 + 25 + 15) = 81`; błąd wynosi 1 pkt.
  Baza uznaje 0°C za korzystne:
  `round(28,7778 + 25 + 25 + 15) = 94`; błąd wynosi 14 pkt.
  Oba wyniki odpowiadają wierszowi S04 w CSV.

  Suma błędów aplikacji to 47 pkt: `47/24 = 1,958333…`.
  Suma błędów bazy wynosi 165 pkt w próbie głównej:
  `165/24 = 6,875`, a w próbie wrażliwości 161 pkt:
  `161/24 = 6,708333…`.

## 5. Interpretacja, ograniczenia i odtworzenie

- Wniosek dotyczący wyboru wariantu, ograniczenia próby oraz polecenie i wynik ponownego uruchomienia:

  Punktacja aplikacji ma MAE niższe o 4,9167 pkt w próbie głównej i 4,7500 pkt
  w próbie wrażliwości. Kryterium 2 pkt jest spełnione w obu przypadkach;
  zmiana progu wiatru nie zmienia wyboru. Pozostawienie punktacji aplikacji
  do dalszej oceny jest uzasadnione na tej próbce: nie potrzebuje dodatkowych
  danych, a większa złożoność obejmuje kilka funkcji przynależności.
  Nie mierzono czasu wykonania obu metod.

  Oceny wzorcowe są opiniami ekspertów dotyczącymi 24 scenariuszy.
  Wynik pokazuje zgodność punktacji z tymi opiniami. Mała liczba scenariuszy
  i brak badania użytkowników ograniczają możliwość uogólnienia wyniku.
  Potwierdzenie skuteczności zaleceń w praktyce wymaga osobnej oceny
  rzeczywistych treningów.

  Odtworzenie z katalogu projektu, w środowisku Python z zależnościami:

  ```powershell
  python -m pip install -r requirements-lab4.txt
  python scripts/compare_scoring_methods.py
  python scripts/compare_scoring_methods.py --output results/lab4/scoring-repeat
  ```

  Oczekiwane wyniki obu uruchomień: 24 przypadki, MAE bazy 6,8750 i 6,7083 pkt,
  MAE aplikacji 1,9583 pkt w obu próbach. Każdy katalog zawiera
  `observations.csv`, `comparison.csv` i `run.json`, także w podkatalogu
  `sensitivity`.

  Kontrola 02.12.2026 w Pythonie 3.12.4 ponownie wykonała funkcje odczytu
  i oceny wyodrębnione bez zmian z kodu skryptu oraz funkcje punktacji
  z backendu. Wszystkie 24 wyniki i błędy obu metod w obu próbach zgadzały się
  z zapisanymi CSV. Pełnego uruchomienia CLI nie wykonano z powodu braku
  scikit-learn w dostępnym środowisku. Kontrola nie zastępuje niezależnego
  odtworzenia przez drugą osobę.

  Agenta AI wykorzystano do sprawdzenia źródeł, uporządkowania opisu
  i porównania obliczeń z CSV. Kontrolę stanowią rachunek S04, sumy błędów
  oraz zgodność wyników jednostkowych.

