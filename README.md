# MarketPulse SPS IF4

Did Airbnb and Marriott outperform the NASDAQ-100 over the past year? How volatile were their returns, and how far did each stock fall from its peak?
MarketPulse compares the three series on the same trading dates. The terminal prints a summary and the Dash app lets you explore shorter periods.

[Project scope](docs/PROJECT_SCOPE.md) · [Issues](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/issues?q=is%3Aissue) · [Backlog](docs/BACKLOG.md) · [Team](TEAM.md) · [Evidence](docs/EVIDENCE.md) · [Contributing](CONTRIBUTING.md)

## Quick start

Use Bash on Linux or WSL with Git, Python 3.12 and `venv`. On Ubuntu 24.04 the packages are `git`, `python3.12` and `python3.12-venv`.
Cloning and installing dependencies require an internet connection.

```bash
git clone https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4.git
cd ProjetFinalPythonGitLinuxSPS_IF4
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
./scripts/check.sh
python src/main.py
./scripts/run_app.sh
```

Open [http://127.0.0.1:8050](http://127.0.0.1:8050). The app reads data at startup. Stop it with **Ctrl+C** before restarting it.
To use another port, run `PORT=8051 ./scripts/run_app.sh`. The host defaults to `127.0.0.1` and can be set with `HOST`.

### Reproduce the offline example

Run these commands from the same directory with the environment active. Both use the [included CSV](data/sample/marketpulse_snapshot.csv) without contacting Yahoo.

```bash
python src/main.py --source sample
MARKETPULSE_SOURCE=sample ./scripts/run_app.sh
```

Look for **OFFLINE SAMPLE**. The [snapshot](data/sample/README.md) was downloaded on 26 December 2026.
It covers 251 common trading dates from 26 December 2025 to 24 December 2026, giving 250 daily returns.

| Series | Return (%) | Gap vs index (pts) | Annualised volatility (%) | Max drawdown (%) | Correlation vs index | Sharpe (rf = 0) |
|---|---:|---:|---:|---:|---:|---:|
| ABNB | 34.94 | 25.74 | 39.32 | -21.48 | 0.29 | 0.96 |
| MAR | 28.83 | 19.63 | 26.41 | -18.16 | 0.21 | 1.10 |
| NDX | 9.20 | 0.00 | 24.32 | -19.84 | 1.00 | 0.49 |

In this sample, both stocks beat the index. Airbnb gained more than Marriott, but its daily returns were more volatile. Marriott had the higher Sharpe ratio.

## Using the dashboard

To reproduce this view with the offline sample, select **1Y**, **Base 100** and all three series.

![MarketPulse dashboard showing Airbnb and Marriott outperforming the NASDAQ-100 over one year, with a performance and risk table below the chart](docs/images/dashboard.png)

- **Period** selects 1M, 3M, 6M, YTD or 1Y. It changes both the chart and the KPI table. The last common date anchors each window.
- **Metric** switches between base 100, cumulative return and the gap against the index. A base of 110 means a 10% gain. A gap of 5 means the stock beat the index by 5 percentage points.
- **Series** hides or shows chart lines. The table keeps all three rows. Gap mode plots only stocks and always uses NDX as the benchmark, even when its box is unchecked.

An empty selection or a period with fewer than two common dates triggers a message. The table shows a dash for an undefined value.

## Data and alignment

| Instrument | Internal ticker | Yahoo symbol | Listing venue or index provider | Unit |
|---|---|---|---|---|
| [Airbnb, Inc., Class A](https://www.sec.gov/Archives/edgar/data/1559720/000155972026000004/abnb-20251231.htm) | `ABNB` | `ABNB` | Nasdaq Global Select Market | USD |
| [Marriott International, Inc., Class A](https://www.sec.gov/Archives/edgar/data/1048286/000104828626000007/mar-20251231.htm) | `MAR` | `MAR` | Nasdaq Global Select Market | USD |
| [NASDAQ-100](https://indexes.nasdaqomx.com/docs/index_versions_ndx.pdf) | `NDX` | `^NDX` | Nasdaq | Index points |

1. By default, `yfinance` requests one rolling year of daily Yahoo Finance prices with `auto_adjust=False`. The provider reads `Adj Close` for split and dividend adjustments and uses `Close` if that field is absent.
2. If a Yahoo request raises `ProviderError` for any ticker, the pipeline uses the snapshot for **all three**. The terminal and dashboard identify the source and report the fallback.
3. For each date and ticker, the cleaner keeps the last row. It drops rows with a missing adjusted close or a non-positive price and reports the counts.
4. The pipeline sorts the dates and retains only dates with a price for every ticker. It reports excluded dates and never forward-fills. Weekends and market holidays add no observations.

## Calculations

Let `P(t)` be the price on a common date, `P(0)` the first price in the selected window and `T` its last date.
`r` denotes simple daily returns in decimal form and `s(r)` their sample standard deviation. Risk calculations use 252 trading days per year.

| Measure | Formula | Unit |
|---|---|---|
| Daily return | `r(t) = P(t) / P(t-1) - 1` | Decimal |
| Base 100 | `B(t) = 100 × P(t) / P(0)` | Base 100 |
| Cumulative return | `R(t) = B(t) - 100` | % |
| Period return | `R(T)` | % |
| Gap vs index | `R_stock(t) - R_NDX(t)`, evaluated at `T` in the table | Percentage points |
| Annualised volatility | `100 × s(r) × √252` | % |
| Max drawdown | `100 × min_t(P(t) / max_{u ≤ t} P(u) - 1)` | % |
| Correlation vs index | Pearson correlation of `r` and `r_NDX` | Unitless |
| Sharpe (rf = 0) | `√252 × mean(r) / s(r)` with a 0% risk-free rate | Unitless |

Base 100 starts at the first common close of **each** window. YTD starts at the first common close in January.
It excludes the move from the previous December close to that first January close. The table rounds results to two decimals after calculation.

### Known limits

- **Short periods.** The offline 1M window contains 22 closes and only 21 returns. The NDX Sharpe is 2.90 over 1M and 0.49 over 1Y. A few observations can strongly affect annualised volatility and Sharpe on a short window.
- **Dividends.** NDX is a price index. It excludes ordinary cash dividends, whereas Marriott's adjusted prices include them. This can increase Marriott's gap relative to a comparison using a total return index.
- **Market hours.** During US trading hours, the last Yahoo row may contain the current price before the closing auction. Live results can therefore change between runs. Use the snapshot for a repeatable comparison.

## Architecture

| Path | Responsibility |
|---|---|
| [src/config.py](src/config.py) | Tickers, Yahoo symbols, benchmark and trading calendar assumptions |
| [src/data/](src/data/) | Yahoo and CSV providers, common schema, cleaning and fallback |
| [src/analytics/](src/analytics/) | Date alignment, period selection, comparisons, risk and the shared KPI table |
| [src/main.py](src/main.py) and [src/app/dashboard.py](src/app/dashboard.py) | Terminal output and interactive Dash/Plotly view |
| [tests/](tests/) and [scripts/](scripts/) | Offline tests, checks, app launcher, snapshot generation and versioning |

## Checks and releases

[check.sh](scripts/check.sh) runs `ruff check .`, `ruff format --check .` and `pytest -q`. Tests use synthetic data, the offline snapshot and temporary Git repositories.
[CI](.github/workflows/ci.yml) runs these checks on Ubuntu with Python 3.12 for branch pushes and pull requests. The lint job uses the same Ruff version as [requirements.txt](requirements.txt).

After a squash merge into `main`, [Release](.github/workflows/release.yml) reruns CI. With the full Git history and tags, [next_version.sh](scripts/next_version.sh) examines the first-parent commits since the highest version tag. The largest applicable change wins.

| Squash title prefix | Effect |
|---|---|
| `feat!:` | Major release |
| `feat:` | Minor release |
| `fix:` | Patch release |
| `docs:`, `ci:`, `test:`, `build:` or `chore:` alone | No release |

The submission uses the squash title `feat!: release v1.0.0 for final submission`.
After successful checks, the workflow creates the annotated tag and publishes the [GitHub Release](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/releases).
