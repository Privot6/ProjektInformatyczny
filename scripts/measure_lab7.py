"""Pomiar pobierania i przetwarzania dzisiejszych danych z rzeczywistych API."""

import csv
from datetime import datetime
import json
from pathlib import Path
import platform
from statistics import median
import sys
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fastapi import HTTPException

from scripts import completeness_lab7 as session
from backend.model import FIELDS
from backend.sources import timestamps

FAST_LIMIT = 2.0
SLOW_LIMIT = 5.0
REPEATS = 5

day = datetime.now(session.ZONE).date()
rows = []

try:
    print("=== TEST WYDAJNOŚCIOWY LAB7 ===")
    print(f"Data: {day.isoformat()}")
    print("Zakres: pobranie z API, przetworzenie, predykcja i zapis SQLite.")
    print("Rozgrzewka...")

    try:
        session.check(day, session.state)
    except HTTPException as exc:
        print(f"Błąd rozgrzewki: {exc.detail}")

    # Właściwe pomiary czasu
    for repeat in range(1, REPEATS + 1):
        start = perf_counter()
        error = ""
        result = {}
        try:
            result = session.check(day, session.state)
        except HTTPException as exc:
            error = str(exc.detail)
        finally:
            elapsed = perf_counter() - start

        # Szybki błąd lub odczyt z cache nie oznacza poprawnego pobrania.
        if not error:
            origins = result.get("origin", {})
            hours = result.get("hours") or []
            if any(origins.get(source) != "network"
                   for source in ("ios_pib_pm10", "open_meteo")):
                error = "Nie pobrano danych z obu API (błąd lub cache)."
            elif (result.get("date") != day.isoformat()
                  or len(hours) != len(timestamps(day))
                  or any(hour.get(field) is None for hour in hours for field in FIELDS)
                  or not result.get("best")):
                error = "Pobrane dane są niekompletne."
            elif result.get("warnings"):
                error = "; ".join(result["warnings"])

        rows.append({
            "repeat": repeat,
            "hours": len(result.get("hours") or []),
            "seconds": elapsed,
            "error": error
        })

        print(f"Pomiar {repeat}/{REPEATS}: {elapsed:.4f} s")
        if error:
            print(f"Błąd: {error}")

    times = [r["seconds"] for r in rows]
    median_time = median(times)

    # Automatyczna ocena wydajności
    if any(row["error"] for row in rows):
        status = "FAIL"
        message = "BŁĄD - nie wszystkie próby pobrały kompletne dane z obu API."
    elif median_time < FAST_LIMIT:
        status = "PASS"
        message = "OK - program działa poprawnie czasowo i szybko."
    elif median_time < SLOW_LIMIT:
        status = "WARNING"
        message = "OSTRZEŻENIE - program działa zbyt wolno."
    else:
        status = "FAIL"
        message = "BŁĄD - bardzo słaba wydajność programu."

    # Zapis wyników
    out = session.ROOT / "results/lab7"
    out.mkdir(parents=True, exist_ok=True)

    with (out / "timing.csv").open(
        "w", encoding="utf-8", newline=""
    ) as stream:
        writer = csv.DictWriter(
            stream, fieldnames=list(rows[0])
        )
        writer.writeheader()
        writer.writerows(rows)

    summary = {
        "python": platform.python_version(),
        "system": platform.system(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "warmup": 1,
        "date": day.isoformat(),
        "repeats": REPEATS,
        "successful_repeats": sum(not row["error"] for row in rows),
        "hours": rows[-1]["hours"],
        "scope": (
            "check: real HTTP to both APIs, read, validation, predict, "
            "score, SQLite write; excludes model training and warmup; "
            "uses a shared HTTP client with connection reuse"
        ),
        "criterion_seconds_median_below": FAST_LIMIT,
        "slow_limit_seconds": SLOW_LIMIT,
        "median_seconds": median_time,
        "min_seconds": min(times),
        "max_seconds": max(times),
        "status": status,
        "message": message
    }

    (out / "timing-summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )

    # Czytelne podsumowanie testu
    print("\n" + "=" * 50)
    print("PODSUMOWANIE TESTU WYDAJNOŚCIOWEGO")
    print("=" * 50)
    print(f"Liczba pomiarów: {REPEATS}")
    print(f"Mediana czasu:   {median_time:.4f} s")
    print(f"Najkrótszy czas: {min(times):.4f} s")
    print(f"Najdłuższy czas: {max(times):.4f} s")
    print(f"Wymagany czas:   poniżej {FAST_LIMIT} s")
    print(f"Status testu:    {status}")
    print(f"Ocena:           {message}")
    print("=" * 50)

finally:
    session.client.close()
    session.temporary.cleanup()

# Zakończenie testu odpowiednim kodem wyjścia
sys.exit(0 if status == "PASS" else 1)
