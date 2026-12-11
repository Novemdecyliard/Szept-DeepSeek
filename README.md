# Szept

Lokalny szkielet komunikatora internetowego.

## Wymagania
- Python 3.11+
- Fedora / Linux
- `python3` i `python3-pip`

## Uruchomienie na Fedorze

```bash
cd Szept
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r backend/requirements.txt
cp backend/.env.example backend/.env
uvicorn app.main:app --app-dir backend --reload
```

Otwórz http://127.0.0.1:8000

Dokumentacja API: http://127.0.0.1:8000/docs

## Ważne
To jest szkielet developerski, a nie gotowy komunikator. Nie wystawiaj serwera developerskiego
`--reload` bezpośrednio do internetu. Publiczne wdrożenie przygotujemy osobno: PostgreSQL,
HTTPS, serwer ASGI produkcyjny, sekrety środowiskowe, kopie zapasowe i ograniczenia dostępu.

SQLite jest używany lokalnie na start. Przed wdrożeniem publicznym przejdziemy na PostgreSQL.
