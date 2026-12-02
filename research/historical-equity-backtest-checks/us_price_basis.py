"""Compare close-to-close changes within AAPL ADJ_D1 observations."""
import csv
import io
from collections import Counter
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

INPUT = Path(__file__).parent / "inputs/sample_us_stocks.zip"
PREFIX = "us_stocks_sample/AAPL/ADJ_D1/"


def observations(path=INPUT):
    by_day, shapes = {}, Counter()
    with ZipFile(path) as archive:
        for member in archive.infolist():
            if not member.filename.startswith(PREFIX) or not member.filename.endswith(".csv"):
                continue
            with archive.open(member) as raw, io.TextIOWrapper(raw, newline="") as stream:
                reader = csv.DictReader(stream)
                for row in reader:
                    stamp = datetime.fromisoformat(row["timestamp"])
                    day = stamp.date().isoformat()
                    if stamp.utcoffset() != timedelta(0) or day != Path(member.filename).stem or day in by_day:
                        raise ValueError(f"invalid timestamp or duplicate key in {member.filename}")
                    prices = tuple(Decimal(row[k]) for k in ("close", "adj_close"))
                    if not all(x.is_finite() and x > 0 for x in prices):
                        raise ValueError(f"invalid closes on {day}")
                    by_day[day] = (*prices, row.get("div_cash"), row.get("split_factor"))
                    shapes[tuple(reader.fieldnames)] += 1
    if len(by_day) < 2:
        raise ValueError("insufficient AAPL observations")
    return by_day, shapes


if __name__ == "__main__":
    days, shapes = observations()
    print(f"{len(days)} paired dates | {min(days)} through {max(days)}")
    for columns, count in sorted(shapes.items(), key=lambda item: -item[1]):
        print(f"{count} rows | {','.join(columns)}")
    print("preceding date -> date | raw close -> close | adjusted close -> close | raw %, adjusted % | div_cash")
    ordered = sorted(days)
    for previous, current in zip(ordered, ordered[1:]):
        raw, adj, cash, split = days[current]
        if cash is not None and Decimal(cash) != 0:
            p_raw, p_adj, *_ = days[previous]
            print(f"{previous} -> {current} | {p_raw} -> {raw} | {p_adj} -> {adj} | "
                  f"{100*(raw/p_raw-1):.6f}, {100*(adj/p_adj-1):.6f} | {cash}")
