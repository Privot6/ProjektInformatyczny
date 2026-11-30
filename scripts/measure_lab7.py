"""Test wydajnościowy lokalnego przepływu z automatyczną oceną czasu."""

import csv
from datetime import date
import json
from pathlib import Path
import platform
from statistics import median
import sys
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import completeness_lab7.py as session

FAST_LIMIT = 2.0
SLOW_LIMIT = 5.0
REPEATS = 5

day = date(2026, 11, 12)
rows = []

try:
    print("=== TEST WYDAJNOŚCIOWY LAB7 ===")
    print("Rozgrzewka...")

    session.check(day, session.state)

    # Właściwe pomiary czasu
    for repeat in range(1, REPEATS + 1):
        start = perf_counter()
        result = session.check(day, session.state)
        elapsed = perf_counter() - start

        rows.append({
            "repeat": repeat,
            "hours": len(result["hours"]),
            "seconds": elapsed
        })

        print(f"Pomiar {repeat}/{REPEATS}: {elapsed:.4f} s")

    times = [r["seconds"] for r in rows]
    median_time = median(times)

    # Automatyczna ocena wydajności
    if median_time < FAST_LIMIT:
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
        "repeats": REPEATS,
        "hours": rows[-1]["hours"],
        "scope": (
            "check: replay HTTP, read, validation, predict, "
            "score, SQLite write; no real network or model training"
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
