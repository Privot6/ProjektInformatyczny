# ADR-001: Zapis danych w SQLite przy backendzie

Status: przyjęta.

Kontekst: backend FastAPI pobiera średnią dobową PM10 i pogodę godzinową.
Przy niedostępności źródła potrzebny jest odczyt danych wybranego dnia
z czasem ich pobrania. Dni, godziny i metadane muszą być zapisywane spójnie.

Decyzja: SQLite w pliku `aerorun.sqlite3` na komputerze backendu.
Warstwa `backend/storage.py` korzysta ze standardowej biblioteki
Pythona `sqlite3`. Zapis dnia, jego godzin i metadanych stanowi jedną
transakcję. Telefon odczytuje wynik przez API FastAPI.

Alternatywa: plik JSON przy backendzie. Pasuje do formatu odpowiedzi,
ale wymaga własnej obsługi atomowej wymiany danych i wyszukiwania
godzin oraz źródeł dla wybranego dnia.

Powód wyboru: SQLite zapewnia transakcje, klucze obce i indeksowany
odczyt po dacie bez osobnego serwera bazy ani dodatkowej biblioteki
do zapisu w Pythonie.

Konsekwencja: trzeba utrzymywać schemat i obsługiwać błędy odczytu oraz
zapisu. Backend szereguje operacje sprawdzenia w swoim procesie.
Błąd transakcji zachowuje poprzedni zapis. Cache nie zapewnia działania
telefonu bez połączenia z FastAPI. API zwraca czasy źródeł, lecz ekran
nie wyświetla tych metadanych.

Warunek ponownego rozważenia: potrzeba pracy wielu procesów backendu
z intensywnym równoczesnym zapisem lub wymaganie działania telefonu
bez połączenia z backendem.
