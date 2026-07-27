import csv
import json
import time
import threading
from pathlib import Path
from typing import Optional

import serial
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware


# =========================
# Configuration
# =========================

SERIAL_PORT = "COM3"
BAUD_RATE = 115200

BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "live_daq_log.csv"

EXPECTED_COLUMNS = [
    "time_ms",
    "mode",
    "angle",
    "vib_mag",
    "rms_vibration",
    "peak_vibration",
    "state",
]

latest_sample: Optional[dict] = None
clients: list[WebSocket] = []
serial_thread_started = False


# =========================
# FastAPI setup
# =========================

app = FastAPI(title="ESP32 Predictive Maintenance DAQ API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # okay for local development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================
# Serial parsing
# =========================

def parse_serial_line(line: str) -> Optional[dict]:
    """
    Parses one ESP32 CSV row.
    Ignores ESP32 boot messages, headers, and corrupted rows.
    """

    line = line.strip()

    if not line:
        return None

    if line.startswith("time_ms"):
        return None

    parts = line.split(",")

    if len(parts) != 7:
        return None

    try:
        return {
            "time_ms": int(parts[0]),
            "mode": parts[1],
            "angle": int(parts[2]),
            "vib_mag": float(parts[3]),
            "rms_vibration": float(parts[4]),
            "peak_vibration": float(parts[5]),
            "state": parts[6],
            "host_timestamp": time.time(),
        }

    except ValueError:
        return None


def append_to_csv(sample: dict) -> None:
    file_exists = LOG_FILE.exists()

    with open(LOG_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=EXPECTED_COLUMNS + ["host_timestamp"],
        )

        if not file_exists:
            writer.writeheader()

        writer.writerow(sample)


# =========================
# Serial reader thread
# =========================

def serial_reader_loop() -> None:
    global latest_sample

    print(f"Opening serial port {SERIAL_PORT} at {BAUD_RATE} baud...")

    while True:
        try:
            with serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1) as ser:
                print("Serial connection established.")

                while True:
                    raw_line = ser.readline()
                    line = raw_line.decode("utf-8", errors="ignore").strip()

                    sample = parse_serial_line(line)

                    if sample is None:
                        continue

                    latest_sample = sample
                    append_to_csv(sample)

                    print(sample)

        except serial.SerialException as error:
            print(f"Serial error: {error}")
            print("Retrying in 3 seconds...")
            time.sleep(3)

        except Exception as error:
            print(f"Unexpected error: {error}")
            print("Retrying in 3 seconds...")
            time.sleep(3)


@app.on_event("startup")
def start_serial_thread():
    global serial_thread_started

    if not serial_thread_started:
        thread = threading.Thread(target=serial_reader_loop, daemon=True)
        thread.start()
        serial_thread_started = True


# =========================
# API routes
# =========================

@app.get("/")
def root():
    return {
        "message": "ESP32 Predictive Maintenance DAQ backend is running",
        "latest_sample": latest_sample,
        "log_file": str(LOG_FILE),
    }


@app.get("/latest")
def get_latest():
    return latest_sample or {"message": "No sample received yet"}


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "serial_port": SERIAL_PORT,
        "baud_rate": BAUD_RATE,
        "latest_sample_available": latest_sample is not None,
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    try:
        last_sent_time = None

        while True:
            if latest_sample is not None:
                current_time = latest_sample["time_ms"]

                if current_time != last_sent_time:
                    await websocket.send_text(json.dumps(latest_sample))
                    last_sent_time = current_time

            await websocket.receive_text()

    except WebSocketDisconnect:
        pass