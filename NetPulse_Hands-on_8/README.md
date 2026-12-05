# NetPulse - Hands-on 8

Independent Django NetPulse implementation using Django MTV, SQLite, and Django Admin.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8085
```

Open:

- Dashboard: http://127.0.0.1:8085/
- Inventory: http://127.0.0.1:8085/devices/
- Admin: http://127.0.0.1:8085/admin/

## Seed

```bash
python manage.py seed_devices
python manage.py seed_devices
```

The first run creates 15 devices. The second run creates none and preserves existing records.

## Validation

```bash
python manage.py check
python manage.py test
python manage.py makemigrations --check --dry-run
```

Fresh database expected counts: 15 total, 11 online, 4 offline, and 5 locations.

## MTV flow

Browser request -> Django URL -> view -> ORM query -> SQLite -> template -> browser response.
