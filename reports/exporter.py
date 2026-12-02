import csv, json
from pathlib import Path
from datetime import datetime, timezone

def export_report(data: dict, path: str) -> Path:
    target = Path(path).expanduser()
    target.parent.mkdir(parents=True, exist_ok=True)
    suffix = target.suffix.lower()
    if suffix == ".json":
        target.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    elif suffix == ".csv":
        with target.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["key", "value"])
            for key, value in data.items(): writer.writerow([key, json.dumps(value, ensure_ascii=False)])
    elif suffix == ".txt":
        target.write_text("\\n".join(f"{k}: {v}" for k, v in data.items()), encoding="utf-8")
    else:
        raise ValueError("Supported report formats: .txt, .csv, .json")
    return target

def report_metadata() -> dict:
    return {"generated_at": datetime.now(timezone.utc).isoformat(), "application": "WHATPASS"}
