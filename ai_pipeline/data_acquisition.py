"""
Data Acquisition Module
=======================
Handles streaming IMU telemetry from an ESP32 board connected to an
MPU6050 sensor. The module abstracts serial communication and exposes
structured samples ready for downstream processing.

HOW TO USE:
-----------
    from ai_pipeline.data_acquisition import IMUDataCollector

    collector = IMUDataCollector(port="/dev/ttyUSB0", baud_rate=115200)
    collector.connect()
    for sample in collector.stream_samples():
        print(sample)  # {'ax': ..., 'ay': ..., 'az': ..., 'gx': ..., 'gy': ..., 'gz': ..., 'timestamp': ...}

HARDWARE EXPECTATIONS:
----------------------
ESP32 firmware should emit comma-separated readings in the format:
    ax,ay,az,gx,gy,gz\n
Acceleration expressed in g (±2g) and gyroscope in °/s (±250°/s) is
assumed, but the parser only requires six numeric values per line.
"""

from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass, asdict
from typing import Dict, Generator, Optional

try:
    import serial  # type: ignore
except ImportError:  # pragma: no cover
    serial = None

_LOGGER = logging.getLogger(__name__)


@dataclass
class IMUSample:
    """Single IMU reading normalized for ingestion."""

    ax: float
    ay: float
    az: float
    gx: float
    gy: float
    gz: float
    timestamp: float

    def to_dict(self) -> Dict[str, float]:
        """Return a dict representation ready for JSON serialization."""
        return asdict(self)

    def to_json(self) -> str:
        """Serialize the sample to a compact JSON line."""
        return json.dumps(self.to_dict(), separators=(",", ":"))


class IMUDataCollector:
    """Stream IMU telemetry from an ESP32 via serial port."""

    def __init__(self, port: str, baud_rate: int = 115200, timeout: float = 1.0) -> None:
        self._port = port
        self._baud_rate = baud_rate
        self._timeout = timeout
        self._serial: Optional["serial.Serial"] = None

    def connect(self) -> None:
        """Open the serial connection to the ESP32."""
        if serial is None:
            raise RuntimeError("pyserial is not installed. Install it with 'pip install pyserial'.")
        if self._serial and self._serial.is_open:
            return
        _LOGGER.info("Opening serial port %s @ %s baud", self._port, self._baud_rate)
        self._serial = serial.Serial(self._port, self._baud_rate, timeout=self._timeout)
        # Give the ESP32 time to reset after opening the port.
        time.sleep(2.0)

    def disconnect(self) -> None:
        """Close the serial connection if it is open."""
        if self._serial and self._serial.is_open:
            _LOGGER.info("Closing serial port %s", self._port)
            self._serial.close()
        self._serial = None

    def _parse_line(self, line: str) -> Optional[IMUSample]:
        """Convert a CSV line into an IMUSample."""
        try:
            values = [float(value) for value in line.strip().split(",")]
        except ValueError:
            _LOGGER.debug("Skipping malformed line: %s", line.strip())
            return None
        if len(values) != 6:
            _LOGGER.debug("Skipping incomplete line: %s", line.strip())
            return None
        ax, ay, az, gx, gy, gz = values
        return IMUSample(ax=ax, ay=ay, az=az, gx=gx, gy=gy, gz=gz, timestamp=time.time())

    def stream_samples(self) -> Generator[IMUSample, None, None]:
        """Yield IMUSample objects indefinitely until the connection closes."""
        if not self._serial or not self._serial.is_open:
            raise RuntimeError("Serial port is not open. Call connect() first.")
        while True:
            line = self._serial.readline().decode(errors="ignore")
            if not line:
                continue
            sample = self._parse_line(line)
            if sample:
                yield sample

    def record_to_file(self, output_path: str, duration_seconds: float) -> None:
        """Record IMU samples to a JSONL file for offline analysis."""
        end_time = time.time() + duration_seconds
        with open(output_path, "w", encoding="utf-8") as file_handle:
            for sample in self.stream_samples():
                file_handle.write(sample.to_json() + "\n")
                if time.time() >= end_time:
                    break
        _LOGGER.info("Saved IMU recording to %s", output_path)
