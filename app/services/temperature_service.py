from datetime import datetime, timezone
import json
import os
from pathlib import Path
import tempfile


DATA_ROOT = Path(
    os.getenv(
        "PRINTOBSERVER_DATA",
        str(Path.home() / "data")
    )
)

W1_DEVICES_DIR = Path("/sys/bus/w1/devices")


class TemperatureService:

    def __init__(
        self,
        data_root: Path = DATA_ROOT,
        w1_devices_dir: Path = W1_DEVICES_DIR
    ):
        self.temperature_dir = data_root / "temperature"
        self.status_file = self.temperature_dir / "status.json"
        self.w1_devices_dir = w1_devices_dir
        self.temperature_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    def _read_temperature(self) -> tuple[str, float]:
        sensors = sorted(
            path for path in self.w1_devices_dir.glob("28-*")
            if (path / "w1_slave").is_file()
        )
        if not sensors:
            raise FileNotFoundError(
                f"No DS18B20 sensor found in {self.w1_devices_dir}"
            )

        sensor = sensors[0]
        lines = (sensor / "w1_slave").read_text(
            encoding="ascii"
        ).splitlines()
        if len(lines) < 2 or not lines[0].rstrip().endswith("YES"):
            raise ValueError(f"Invalid sensor response from {sensor.name}")

        temperature_marker = "t="
        temperature_position = lines[1].rfind(temperature_marker)
        if temperature_position < 0:
            raise ValueError(f"Temperature value missing from {sensor.name}")

        temperature_milli_celsius = int(
            lines[1][temperature_position + len(temperature_marker):]
        )
        return sensor.name, temperature_milli_celsius / 1000.0

    def update_status(self) -> dict[str, str | float | None]:
        status = {
            "service": "temperature",
            "last_update": datetime.now(timezone.utc).isoformat(),
            "status": "running",
            "sensor_id": None,
            "temperature_c": None,
            "error": None
        }

        try:
            sensor_id, temperature_c = self._read_temperature()
            status["sensor_id"] = sensor_id
            status["temperature_c"] = temperature_c
        except (OSError, ValueError) as error:
            status["status"] = "error"
            status["error"] = str(error)

        temporary_file = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.temperature_dir,
                prefix=".status-",
                suffix=".tmp",
                delete=False
            ) as file:
                temporary_file = Path(file.name)
                json.dump(status, file, indent=4)

            os.replace(temporary_file, self.status_file)
        finally:
            if temporary_file is not None:
                temporary_file.unlink(missing_ok=True)

        return status
