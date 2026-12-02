"""Emit validated BHP.AU daily observations as a single chronological CSV."""
import csv
import io
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

INPUT = Path(__file__).parent / "inputs/sample_au_stocks.zip"
PREFIX = "au_stocks_sample/BHP.AU/D1/"
FIELDS = ["open", "high", "low", "close", "volume"]


def bars(path=INPUT):
    by_day = {}
    with ZipFile(path) as archive:
        for member in archive.infolist():
            if not member.filename.startswith(PREFIX) or not member.filename.endswith(".csv"):
                continue
            with archive.open(member) as raw, io.TextIOWrapper(raw, newline="") as stream:
                reader = csv.DictReader(stream)
                if reader.fieldnames != ["", *FIELDS]:
                    raise ValueError(f"unexpected header in {member.filename}")
                for row in reader:
                    day = date.fromisoformat(row[""])
                    if day in by_day or day.isoformat() != Path(member.filename).stem:
                        raise ValueError(f"duplicate or mismatched session {day}")
                    values = [Decimal(row[key]) for key in FIELDS]
                    if not all(x.is_finite() for x in values):
                        raise ValueError(f"nonfinite observation on {day}")
                    opening, high, low, close, volume = values
                    if not (0 < low <= min(opening, close) <= max(opening, close) <= high and volume >= 0):
                        raise ValueError(f"invalid daily bar on {day}")
                    by_day[day] = values
    if not by_day:
        raise ValueError("BHP.AU daily selection is empty")
    return sorted(by_day.items())


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["Date", "Open", "High", "Low", "Close", "Volume"])
    for session, values in bars():
        writer.writerow([session, *values])
