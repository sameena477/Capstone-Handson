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

Hands-on 2 additions:

- `GET /devices/summary` reports totals, online/offline counts, and sorted unique device types.
- `GET /devices/{device_id}/probe` returns a deterministic simulated probe result without changing status or alerts.
- `python -m examples.async_probe_demo` compares sequential and concurrent async probes.

The baseline commit for Hands-on 1 is retained, and Hands-on 2 changes are committed separately. No SQLite, SQLAlchemy, database, or external monitoring service is used.
