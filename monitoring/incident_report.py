import csv
from pathlib import Path
from statistics import mean

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOG_FILE = PROJECT_ROOT / "logs" / "health_log.csv"
REPORT_FILE = PROJECT_ROOT / "logs" / "incident_report.txt"

if not LOG_FILE.exists():
    raise SystemExit("Monitoring log not found.")

with open(LOG_FILE, encoding="utf-8") as file:
    records = list(csv.DictReader(file))

if not records:
    raise SystemExit("No monitoring data available.")

total_checks = len(records)

successful_checks = sum(
    row["Status"] in ("UP", "RECOVERED")
    for row in records
)

failed_checks = sum(
    row["Status"] == "DOWN"
    for row in records
)

availability = (successful_checks / total_checks) * 100

response_times = [
    float(row["Response_Time_ms"])
    for row in records
    if row["Response_Time_ms"]
    and row["Status"] in ("UP", "RECOVERED")
]

downtimes = [
    float(row["Downtime_seconds"])
    for row in records
    if row["Status"] == "RECOVERED"
    and row["Downtime_seconds"]
]

resolved_incidents = len(downtimes)

total_downtime = sum(downtimes)

mttr = (
    f"{mean(downtimes):.2f} seconds"
    if downtimes else "N/A"
)

avg_response = (
    f"{mean(response_times):.2f} ms"
    if response_times else "N/A"
)

current_status = records[-1]["Status"]

report = f"""
========================================
       SHIPFLOW RELIABILITY REPORT
========================================

Total Health Checks    : {total_checks}
Successful Checks      : {successful_checks}
Failed Checks          : {failed_checks}

Check Availability     : {availability:.2f}%
Resolved Incidents     : {resolved_incidents}
Resolved Downtime      : {total_downtime:.2f} seconds
MTTR                   : {mttr}
Average Response Time  : {avg_response}

Last Recorded Status   : {current_status}

========================================
"""

print(report)

REPORT_FILE.write_text(report, encoding="utf-8")

print("Report saved successfully.")