from datetime import datetime, timezone

import structlog


logger = structlog.get_logger("netpulse.events")


def create_offline_alert(repository, device_id: str) -> dict:
    alert = {
        "device_id": device_id,
        "message": f"Device {device_id} changed from online to offline",
        "timestamp": datetime.now(timezone.utc),
    }
    saved = repository.save_alert(alert)
    logger.info("offline_alert_created", device_id=device_id)
    return saved
