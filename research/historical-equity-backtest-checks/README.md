# Three checks before a historical equity backtest

After downloading the two stock samples, run these examples offline with Python 3.12.3 or a compatible Python 3.11+ interpreter. They use the standard library and the public files in `inputs/`. Run the commands from this directory. Each input is vendor-published. The checks describe the sampled observations only.

```sh
curl -fL https://powakadata.com/sample_au_stocks.zip -o inputs/sample_au_stocks.zip
curl -fL https://powakadata.com/sample_us_stocks.zip -o inputs/sample_us_stocks.zip
python3 -B check_examples.py
python3 -B asx_daily.py > bhp_daily.csv
python3 -B us_price_basis.py
python3 -B nasdaq_universe.py 2024-12-20 2024-12-23 2026-06-22 2026-09-15 2026-09-16
```

## 1. Construct a chronological ASX daily feed

A header-based loader can silently ignore the first column in the BHP.AU daily files. The first header cell is empty, but its values are the session dates. Select only `au_stocks_sample/BHP.AU/D1/`, read the date explicitly, cross-check it against the filename, reject duplicate dates, and check OHLC bounds and finite nonnegative volume. Sorting on the parsed date produces one row per observed session. A missing calendar day is left missing. A session label carries no intraday or UTC timestamp.

Expected output is one header and 180 rows, August 21, 2025 through May 7, 2026. The first close is 42.060001373291016 and the last close is 58.52000045776367. The columns are `Date,Open,High,Low,Close,Volume`. For Backtrader's GenericCSVData mapping, these correspond to field indices 0 through 5, with `dtformat="%Y-%m-%d"`, `time=-1` and `openinterest=-1`. For Backtesting.py, the documented input is an OHLC DataFrame, with an optional Volume column and preferably a datetime index. A pandas user can read this particular output with `pd.read_csv("bhp_daily.csv", index_col="Date", parse_dates=["Date"])`. The checks exercise CSV production and re-reading. Framework execution remains unverified. [Source walkthrough](https://powakadata.com/historical-stock-data-python.html#exchange-csv) · [Backtrader mapping](https://www.backtrader.com/blog/posts/2015-08-04-generic-csv-datafeed/generic-csv-datafeed/) · [Backtesting.py Data section](https://kernc.github.io/backtesting.py/doc/examples/Quick%20Start%20User%20Guide.html)

For the BHP sample’s product context, see [ASX Historical Stock Data](https://powakadata.com/asx-historical-data.html).

## 2. Compare two definitions of AAPL's close

Within `us_stocks_sample/AAPL/ADJ_D1/`, pair the ordinary `close` and `adj_close` on the same timestamp. Use a single price family in both the numerator and denominator of each change. This sidesteps differences in coverage and source semantics between the D1 and ADJ_D1 folders. The calculation is `100 × (current / previous − 1)`, using the preceding observed date. Preserve the source UTC offset when reading these daily labels.

| Sample dates | Ordinary closes | Adjusted closes | Ordinary change | Adjusted change | Current div_cash |
|---|---|---|---:|---:|---:|
| Nov 7 → Nov 10, 2025 | 268.47 → 269.43 | 267.9574839875 → 269.1751549767 | +0.357582% | +0.454427% | 0.26 |
| Feb 6 → Feb 9, 2026 | 278.12 → 274.62 | 277.85693539 → 274.62 | −1.258450% | −1.164965% | 0.26 |

Both closes exist on 180 dates. Of those rows, 179 supply both complete OHLC families and dividend/split fields. The May 4, 2026 row supplies adjusted close only alongside ordinary OHLCV. Its missing dividend is unknown. A full adjusted-bar analysis would have to exclude that row or obtain the missing fields. Substituting its ordinary open, high or low would change the basis. The two changes above describe input series. The files alone establish neither investable total returns nor when revisions or announcements became knowable. [Stock-file guide](https://powakadata.com/historical-stock-data-python.html#equity-universes) · [Corporate-action date and revision limits](https://powakadata.com/us-corporate-actions-backtesting.html)

For the AAPL sample’s product context, see [US Stocks Historical Data](https://powakadata.com/us-stocks-historical-data.html).

## 3. Select eligible Nasdaq sample IDs on a signal date

Use the interval rule `effective_from <= day < effective_to`. The source window begins at the opening anchor on August 1, 2016. A window-censored start describes membership already present at that boundary. A right-censored end extends only through the documented September 15, 2026 cutoff. Querying outside the window returns UNKNOWN. The script rejects overlapping active intervals for a research ID.

SMCI's sample ID ends December 23, 2024. Four example IDs qualify on December 20 and three on December 23. CRWV first qualifies on June 22, 2026. Three sampled IDs remain eligible at the cutoff and September 16 returns UNKNOWN. Use the printed research IDs for joins. The labels alongside them can be retrospective. Only five intervals are present, so the sizes above cannot be used as historical index counts. Membership-effective dates alone also supply no announcement timestamp for an intraday signal. The sample belongs to continuation release `PIT-NDX100-R4.2-CONT-20260915-D1`. [Pinned sample contract](https://github.com/powakadata/powakadata-samples/blob/0be13cba45e0acc08172969f94ae401874ac76e8/samples/nasdaq100-point-in-time/README.md) · [Original reconstruction](https://github.com/powakadata/powakadata-samples/blob/0be13cba45e0acc08172969f94ae401874ac76e8/examples/reconstruct_nasdaq100_universe.py)

The five-row CSV comes from the legacy continuation release identified above. [Nasdaq-100 Quant Research Pro V2](https://powakadata.com/nasdaq100-quant-research-pro-v2.html) is a separate commercial product.

## Reproduce from the public originals

The inputs below were retrieved December 2, 2026. The ZIP URLs can change. `check_examples.py` verifies the two downloaded ZIPs and the included legacy CSV before checking the outputs. A future download with a different digest is a new sample revision.

| Public input | Bytes | SHA-256 |
|---|---:|---|
| [ASX sample ZIP](https://powakadata.com/sample_au_stocks.zip) | 420667 | `398e76f88626f4c4b9ba7d43acd8213dd064e29e5134e83b57fe91f95662a72b` |
| [US sample ZIP](https://powakadata.com/sample_us_stocks.zip) | 635313 | `f0334bf4de603a10e85fb027551e952f45418dfbfa7ef9aa782adc0ad54b494c` |
| [Nasdaq interval CSV at commit 0be13cb](https://raw.githubusercontent.com/powakadata/powakadata-samples/0be13cba45e0acc08172969f94ae401874ac76e8/samples/nasdaq100-point-in-time/INTERVAL_SAMPLE.csv) | 719 | `7b9cc899bcc9853dc2aa9f8e390d859657c49b13b2bc4c4dbeca1bf878442e30` |
