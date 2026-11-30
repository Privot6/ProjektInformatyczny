
"""Test kompletności aktualnych danych dla dzisiejszego dnia.

Uruchom: python scripts/completeness_lab7.py
Dane są pobierane z API, a SQLite powstaje w katalogu tymczasowym.
"""

import json
from datetime import date, datetime
from pathlib import Path
import ssl
import sys
import tempfile
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import httpx
from backend import storage
from backend.main import check
from backend.model import ZONE, train
from backend.sources import PM10_URL

temporary = tempfile.TemporaryDirectory(prefix="aerorun-lab7-")
work = Path(temporary.name)

model, metrics = train()

# Tylko testowe połączenie z API PM10 pomija weryfikację certyfikatu.
pm10_origin = httpx.URL(PM10_URL)
client = httpx.Client(
    verify=ssl.create_default_context(),
    mounts={
        f"https://{pm10_origin.host}:443": httpx.HTTPTransport(verify=False)
    },
    timeout=15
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
        result = show(datetime.now(ZONE).date().isoformat(), "completeness")
    finally:
        client.close()
        temporary.cleanup()
