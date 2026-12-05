# NetPulse - Hands-on 3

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

The application is a modular monolith backed by the local `netpulse.db` SQLite file. Registered devices and alerts persist across Uvicorn restarts. No SQL database server is required.

Hands-on 2 additions:

- `GET /devices/summary` reports totals, online/offline counts, and sorted unique device types.
- `GET /devices/{device_id}/probe` returns a deterministic simulated probe result without changing status or alerts.
- `python -m examples.async_probe_demo` compares sequential and concurrent async probes.

The baseline commits for Hands-on 1 and Hands-on 2 are retained separately. Hands-on 3 replaces only storage: `DeviceRepository` remains the shared contract, `SQLAlchemyDeviceRepository` supplies SQLite operations, and `DeviceService` keeps the business rules.

Hands-on 4 adds structured JSON application events with one `request_id` per HTTP request. A supplied X-Request-ID is accepted only when 1-64 characters and contains letters, numbers, underscore, or hyphen; otherwise a UUID is generated. `request_id` correlates one HTTP request across route, service, alert and completion events; `device_id` identifies the affected device.

Use INFO events for successful workflows, WARNING events for handled 404/409 domain errors, and ERROR events for unexpected exceptions. JSON events include stable fields such as `event`, `level`, `timestamp`, `request_id`, `device_id`, `status_code`, `method`, `path`, and `duration_ms`. Sensitive field names are masked as `***`. Never log request bodies, credentials, authorization headers, or raw payload-derived secrets.

Example trace:

```json
{"event":"device_status_changed","level":"info","timestamp":"2026-12-05T11:31:09Z","request_id":"lab-trace-401","device_id":"RTR-401","status":"offline"}
{"event":"offline_alert_created","level":"info","timestamp":"2026-12-05T11:31:09Z","request_id":"lab-trace-401","device_id":"RTR-401"}
{"event":"request_completed","level":"info","timestamp":"2026-12-05T11:31:09Z","request_id":"lab-trace-401","method":"PATCH","path":"/devices/{device_id}/status","status_code":200,"duration_ms":3.2}
```

## Python runtime and ASGI

- Uvicorn is the ASGI server.
- FastAPI is the ASGI application framework.
- ASGI supports async endpoints, so `GET /devices/{device_id}/probe` can await the simulated probe.
- SQLAlchemy database operations in this beginner lab use synchronous FastAPI routes and sessions for predictable SQLite behavior. An async route performs a database lookup only for the probe; the lab documents that trade-off rather than using a real threaded production database setup.
- WSGI is an older synchronous Python web interface. ASGI extends the runtime model to support asynchronous request and I/O patterns.

For a clean Swagger walkthrough, stop Uvicorn and remove `netpulse.db` only if disposable lab data is acceptable, then restart. `netpulse.db` and Python cache files are excluded from Git.

## Hands-on 5

Seed and verify the 15-device SQLite demo:

```bash
python scripts/seed_devices.py
python scripts/seed_devices.py
python -m pytest -q
python -m uvicorn app.main:app --reload
```

Run the React dashboard in a second terminal:

```bash
cd frontend
npm install
npm run build
npm run dev
```

Open FastAPI at `http://127.0.0.1:8000/docs` and the dashboard at the Vite URL shown by `npm run dev`, normally `http://localhost:5173`. The Vite proxy forwards `/api/devices` to `http://127.0.0.1:8000/devices`; no fake device data is stored in React.
