"""Return sample research IDs eligible on a date within the source observation window."""
import argparse
import csv
from datetime import date
from pathlib import Path

INPUT = Path(__file__).parent / "inputs/INTERVAL_SAMPLE.csv"
FIRST, LAST = date(2016, 8, 1), date(2026, 9, 15)


def select(day, path=INPUT):
    if not FIRST <= day <= LAST:
        return None
    eligible = {}
    with path.open(newline="") as source:
        for row in csv.DictReader(source):
            start = date.fromisoformat(row["effective_from"])
            end = date.fromisoformat(row["effective_to"]) if row["effective_to"] else None
            if row["start_boundary_semantics"] not in {"EXACT", "WINDOW_CENSORED"}:
                raise ValueError("unknown start semantics")
            if row["end_boundary_semantics"] != ("EXACT" if end else "RIGHT_CENSORED") or (end and end <= start):
                raise ValueError("invalid interval")
            if start <= day and (end is None or day < end):
                key = row["research_security_id"]
                if key in eligible:
                    raise ValueError(f"overlapping intervals for {key}")
                eligible[key] = row["security_lineage_label"]
    return eligible


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dates", nargs="*", type=date.fromisoformat,
                        default=list(map(date.fromisoformat, ["2024-12-20", "2024-12-23", "2026-06-22", "2026-09-16"])))
    for day in parser.parse_args().dates:
        members = select(day)
        print(day, "UNKNOWN (outside sample authority)" if members is None else
              ", ".join(f"{key} ({label})" for key, label in sorted(members.items())))
