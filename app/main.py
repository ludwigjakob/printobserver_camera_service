import time

from app.services.camera_service import CameraService
from app.services.temperature_service import TemperatureService


camera = CameraService()
temperature = TemperatureService()

print(
    "PrintObserver Camera Service started",
    flush=True
)

while True:

    try:
        camera.update_latest()
        camera.update_status()

        print(
            "latest.jpg updated",
            flush=True
        )

    except Exception as e:
        print(
            f"Camera error: {e}",
            flush=True
        )

    try:
        temperature_status = temperature.update_status()
        print(
            f"Temperature: {temperature_status['status']}"
            + (
                f" ({temperature_status['temperature_c']} °C)"
                if temperature_status["temperature_c"] is not None
                else f" ({temperature_status['error']})"
            ),
            flush=True
        )
    except Exception as e:
        print(
            f"Temperature service error: {e}",
            flush=True
        )

    time.sleep(5)