"""Offline regression checks on the three public teaching inputs."""
import csv
import hashlib
import subprocess
import sys
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import asx_daily
import nasdaq_universe
import us_price_basis

HERE = Path(__file__).resolve().parent
EXPECTED = {
    "sample_au_stocks.zip": "398e76f88626f4c4b9ba7d43acd8213dd064e29e5134e83b57fe91f95662a72b",
    "sample_us_stocks.zip": "f0334bf4de603a10e85fb027551e952f45418dfbfa7ef9aa782adc0ad54b494c",
    "INTERVAL_SAMPLE.csv": "7b9cc899bcc9853dc2aa9f8e390d859657c49b13b2bc4c4dbeca1bf878442e30",
}
for name, expected in EXPECTED.items():
    assert hashlib.sha256((HERE/"inputs"/name).read_bytes()).hexdigest() == expected, name

def run(script):
    return subprocess.check_output([sys.executable, "-B", str(HERE/script)])

bars = run("asx_daily.py")
assert hashlib.sha256(bars).hexdigest() == "768b7e7fe849710ad06cb812011858398a299bb023c33307e886192ea0e5b5bd"
rows = list(csv.DictReader(bars.decode().splitlines()))
assert len(rows) == len({r["Date"] for r in rows}) == 180
with TemporaryDirectory() as tmp:
    path = Path(tmp)/"duplicate.zip"
    with ZipFile(path, "w") as out:
        out.writestr(asx_daily.PREFIX+"2025-08-21.csv", ",open,high,low,close,volume\n" + "2025-08-21,2,3,1,2,10\n"*2)
    try:
        asx_daily.bars(path)
    except ValueError as exc:
        assert "duplicate" in str(exc)
    else:
        raise AssertionError("duplicate session accepted")

prices, schemas = us_price_basis.observations()
assert len(prices) == 180 and sorted(schemas.values()) == [1, 179]
assert prices["2026-05-04"][2] is None
assert b"0.357582, 0.454427" in run("us_price_basis.py")
assert b"-1.258450, -1.164965" in run("us_price_basis.py")
def labels(day):
    members = nasdaq_universe.select(date.fromisoformat(day))
    return None if members is None else set(members.values())
assert labels("2024-12-20") - labels("2024-12-23") == {"SMCI"}
assert labels("2026-06-22") - labels("2026-06-19") == {"CRWV"}
assert labels("2016-08-01") == {"MSFT"} and labels("2016-07-31") is None
assert labels("2026-09-15") == {"MSFT", "ABNB", "CRWV"} and labels("2026-09-16") is None
assert b"2026-09-16 UNKNOWN" in run("nasdaq_universe.py")
print("PASS | pinned inputs, three command-line examples, duplicate rejection, schema drift and interval boundaries")
