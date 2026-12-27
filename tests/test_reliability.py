from pathlib import Path
import shutil
import subprocess
import sys


def test_reliability_report(tmp_path):

    # Create an isolated testing environment
    root = Path(__file__).resolve().parent.parent

    monitoring = tmp_path / "monitoring"
    logs = tmp_path / "logs"

    monitoring.mkdir()
    logs.mkdir()

    script = monitoring / "incident_report.py"

    shutil.copy(
        root / "monitoring" / "incident_report.py",
        script
    )

    # Create simulated monitoring data
    test_data = (
        "Timestamp,Status,HTTP_Code,"
        "Response_Time_ms,Downtime_seconds\n"
        "10:00:00,UP,200,20,\n"
        "10:00:05,DOWN,,,\n"
        "10:00:10,RECOVERED,200,30,5\n"
        "10:00:15,UP,200,10,\n"
    )

    (logs / "health_log.csv").write_text(
        test_data,
        encoding="utf-8"
    )

    # Execute the actual reporting script
    subprocess.run(
        [sys.executable, str(script)],
        check=True
    )

    report = (logs / "incident_report.txt").read_text(
        encoding="utf-8"
    )

    # Extract report values
    metrics = {
        key.strip(): value.strip()
        for line in report.splitlines()
        if ":" in line
        for key, value in [line.split(":", 1)]
    }

    # Validate actual calculations
    assert metrics["Total Health Checks"] == "4"
    assert metrics["Successful Checks"] == "3"
    assert metrics["Failed Checks"] == "1"
    assert metrics["Check Availability"] == "90.00%"
    assert metrics["Resolved Incidents"] == "1"
    assert metrics["MTTR"] == "5.00 seconds"
    assert metrics["Average Response Time"] == "20.00 ms"


def test_missing_monitoring_log(tmp_path):

    root = Path(__file__).resolve().parent.parent

    monitoring = tmp_path / "monitoring"
    monitoring.mkdir()

    script = monitoring / "incident_report.py"

    shutil.copy(
        root / "monitoring" / "incident_report.py",
        script
    )

    result = subprocess.run(
        [sys.executable, str(script)],
        capture_output=True,
        text=True
    )

    assert result.returncode != 0
    assert "Monitoring log not found" in result.stderr