import requests
import time
import csv
from datetime import datetime
from pathlib import Path


# Application configuration
URL = "http://127.0.0.1:8080"
CHECK_INTERVAL = 5
TIMEOUT = 3

# Configure log storage
PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOG_FILE = PROJECT_ROOT / "logs" / "health_log.csv"

LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

# Create CSV headers
if not LOG_FILE.exists() or LOG_FILE.stat().st_size == 0:
    with open(LOG_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([
            "Timestamp",
            "Status",
            "HTTP_Code",
            "Response_Time_ms",
            "Downtime_seconds"
        ])

# Track server downtime
downtime_start = None

print("===================================")
print("     SHIPFLOW HEALTH MONITOR")
print("===================================")
print(f"Monitoring: {URL}")
print(f"Check interval: {CHECK_INTERVAL} seconds")
print("Press CTRL+C to stop monitoring")
print("===================================")

try:
    while True:
        check_start = time.monotonic()
        timestamp = datetime.now().astimezone().isoformat(
            timespec="seconds"
        )

        http_code = None
        response_time = None
        downtime = None

        try:
            response = requests.get(
                URL,
                timeout=TIMEOUT,
                allow_redirects=False
            )

            http_code = response.status_code

            response_time = round(
                (time.monotonic() - check_start) * 1000, 2
            )

            healthy = http_code == 200

        except requests.RequestException:
            healthy = False

        if healthy:
            if downtime_start is not None:
                downtime = round(
                    check_start - downtime_start, 2
                )

                status = "RECOVERED"

                print(
                    f"[{timestamp}] RECOVERED | "
                    f"Observed downtime: {downtime} seconds"
                )

                downtime_start = None

            else:
                status = "UP"

                print(
                    f"[{timestamp}] UP | "
                    f"HTTP {http_code} | "
                    f"{response_time} ms"
                )

        else:
            status = "DOWN"

            if downtime_start is None:
                downtime_start = check_start

            print(
                f"[{timestamp}] DOWN | "
                f"HTTP {http_code or 'Connection Failed'}"
            )

        # Save monitoring results
        with open(
            LOG_FILE, "a", newline="", encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                timestamp,
                status,
                http_code,
                response_time,
                downtime
            ])

        # Maintain the five-second checking interval
        elapsed = time.monotonic() - check_start

        time.sleep(max(0, CHECK_INTERVAL - elapsed))

except KeyboardInterrupt:
    print("\nMonitoring stopped.")