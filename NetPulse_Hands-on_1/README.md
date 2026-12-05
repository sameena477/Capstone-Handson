# NetPulse - Hands-on 1

Run the API:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for Swagger UI.

Run tests:

```bash
python -m pytest -q
```

The application is an in-memory modular monolith. It stores devices and alerts in Python objects only; restarting the server resets the state.
