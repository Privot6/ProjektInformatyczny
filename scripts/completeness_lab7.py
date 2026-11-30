
"""Test kompletności danych i poprawności lokalnego przepływu.

Uruchom: python scripts/completeness_lab7.py
Próbka i SQLite są kopiami w katalogu tymczasowym.
"""

import json
from datetime import date
from pathlib import Path
import shutil
import sys
import tempfile
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import httpx
from backend import storage
from backend.main import check
from backend.model import train

temporary = tempfile.TemporaryDirectory(prefix="aerorun-lab7-")
work = Path(temporary.name)

shutil.copyfile(ROOT / "data/raw/sample.json", work / "sample.json")
sample = json.loads(
    (work / "sample.json").read_text(encoding="utf-8")
)

mode = "archive"


def replay(request):
    if mode == "offline":
        return httpx.Response(503)

    key = (
        "ios_pib_pm10"
        if request.url.host == "api.prognozy.ios.edu.pl"
        else "open_meteo"
    )

    return httpx.Response(200, json=sample[key])


model, metrics = train()

client = httpx.Client(
    transport=httpx.MockTransport(replay)
)

state = SimpleNamespace(
    model=model,
    db=work / "completeness.sqlite3",
    backoff={},
    client=client
)

storage.initialize(state.db)


def show(day, name):
    """Wykonaj test i oceń kompletność otrzymanych danych."""

    result = check(date.fromisoformat(day), state)

    destination = ROOT / "results/lab7" / (name + ".json")
    destination.parent.mkdir(parents=True, exist_ok=True)

    destination.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )

    print("\n=== OTRZYMANE DANE ===")

    print(json.dumps({
        "date": result.get("date"),
        "hours": len(result.get("hours") or []),
        "pm10": result.get("pm10_daily_mean"),
        "best": result.get("best"),
        "origin": result.get("origin"),
        "warnings": result.get("warnings")
    }, ensure_ascii=False, indent=2))

    # Sprawdzenie kompletności danych
    errors = []

    required_fields = [
        "date",
        "hours",
        "pm10_daily_mean",
        "best",
        "origin",
        "warnings"
    ]

    for field in required_fields:
        if field not in result or result[field] is None:
            errors.append(f"Brak wymaganego pola: {field}")

    if str(result.get("date")) != day:
        errors.append("Nieprawidłowa data wyniku.")

    hours = result.get("hours") or []

    if len(hours) != 24:
        errors.append(
            f"Niekompletne dane godzinowe: {len(hours)}/24."
        )

    if result.get("pm10_daily_mean") is None:
        errors.append("Brak średniego stężenia PM10.")

    if result.get("best") is None or result.get("best") in ("", [], {}):
        errors.append("Brak rekomendacji najlepszej godziny.")

    if not result.get("origin"):
        errors.append("Brak informacji o źródle danych.")

    warnings = result.get("warnings") or []

    # Podsumowanie testu
    print("\n" + "=" * 60)
    print("PODSUMOWANIE TESTU KOMPLETNOŚCI DANYCH")
    print("=" * 60)

    if errors:
        print("Status testu: FAIL")
        print("Ocena: Dane są niekompletne lub nieprawidłowe.")

        print("\nWykryte problemy:")
        for error in errors:
            print(f" - {error}")

        print(
            "\nSystem nie spełnia wszystkich wymagań "
            "dotyczących kompletności danych."
        )

    elif warnings:
        print("Status testu: WARNING")
        print(
            "Ocena: Dane są kompletne w zakresie testu, "
            "jednak system zgłosił ostrzeżenia."
        )

        print(f"Ostrzeżenia: {warnings}")

    else:
        print("Status testu: PASS")
        print(
            "Ocena: Dane są kompletne i spełniają "
            "wszystkie sprawdzane wymagania."
        )
        print(
            "System poprawnie zwrócił dane dla 24 godzin, "
            "średnie stężenie PM10, rekomendację najlepszej "
            "godziny oraz informacje o źródle danych."
        )
        print(
            "Nie wykryto braków ani ostrzeżeń. "
            "Test kompletności zakończył się pomyślnie, "
            "a sprawdzany przepływ działa prawidłowo."
        )

    print("=" * 60)
    print(f"Wyniki zapisano w: {destination}")

    return result


if __name__ == "__main__":
    try:
        print("=== TEST KOMPLETNOŚCI DANYCH LAB7 ===")
        result = show("2026-11-12", "completeness")
    finally:
        client.close()
        temporary.cleanup()
