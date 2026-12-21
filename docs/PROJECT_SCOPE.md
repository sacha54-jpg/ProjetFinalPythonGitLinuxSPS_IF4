# Initial project scope: MarketPulse SPS IF4

| | |
|---|---|
| Group | SPS IF4 |
| Repository | https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4 |
| Team lead | Pierre RANCON (@Pierre-gfp) |
| Members | Pierre RANCON (@Pierre-gfp), Sacha AUDOUY (@sacha54-jpg), Simon PRIHNENKO (@simprih) |
| Validation status | Universe validated by the instructor (group assignment list) |

## 1. Financial question and audience

**Question**: over the last twelve months, did two Nasdaq-listed travel and lodging leaders, one digital platform (Airbnb) and one traditional hotel group (Marriott), outperform or underperform the NASDAQ-100, and at what level of risk?

The NASDAQ-100 is dominated by technology. Comparing two stocks from the same sector (travel, leisure) but with opposite business models (asset-light digital platform vs branded hotel operator) against this index shows whether the sector follows tech, and whether the "platform" model behaves more like a tech stock.

**Audience**: students and junior analysts who want a quick read of relative performance and risk.

## 2. Universe

| Role | Instrument | Canonical ticker | Yahoo symbol | Listing venue | Link with the index |
|---|---|---|---|---|---|
| Benchmark | NASDAQ-100 | `NDX` | `^NDX` | Nasdaq index | Common benchmark |
| Instrument A | Airbnb, Inc. (Class A) | `ABNB` | `ABNB` | Nasdaq Global Select Market | NASDAQ-100 constituent |
| Instrument B | Marriott International, Inc. (Class A) | `MAR` | `MAR` | Nasdaq Global Select Market | NASDAQ-100 constituent |

- AAPL (used in the labs) is excluded, as required.
- Two distinct instruments, two different issuers, same currency (USD), same venue and same trading calendar as the index.
- Availability checked: the three symbols return 251 common trading days over one year from Yahoo Finance (test run on 2026-12-19).

## 3. Data

| Item | Choice |
|---|---|
| Source | Yahoo Finance (`yfinance` library); Bloomberg not used (access not guaranteed) |
| Period | rolling one year, identical for the three series |
| Frequency | daily (Nasdaq trading days) |
| Fields | date, open, high, low, close, adj_close, volume |
| Analysed price | `adj_close` (adjusted for dividends and splits); for the index, adj_close = close |
| Comparability | ^NDX is a price index (dividends are not reinvested), while ABNB and MAR use dividend-adjusted prices. ABNB pays no dividend and MAR pays a small one, so MAR's gap vs the index is slightly overstated. This is a known limitation, stated in the README and the dashboard notes. |
| Non-trading days | weekends and US holidays are absent from all three series: no treatment needed |
| Missing dates | inner join on common dates; no filling (no forward-fill); number of excluded dates is displayed |
| Quality checks | duplicate date/ticker rows, missing prices, prices ≤ 0: rows removed and counted |
| Offline mode | dated Yahoo snapshot `data/sample/marketpulse_snapshot.csv`, labelled "SAMPLE", never shown as LIVE |
| Tests | deterministic synthetic series in `tests/`, no network access |

## 4. KPIs and charts

Required KPIs: base 100, daily returns, cumulative performance, performance gap ABNB vs NDX and MAR vs NDX.
Optional KPIs retained: annualised volatility, maximum drawdown, correlation with the index, Sharpe ratio (risk-free rate = 0).

### Dash page (sketch)

```
┌──────────────────────────────────────────────────────────────┐
│ MarketPulse: Airbnb and Marriott vs the NASDAQ-100           │
│ Index · Instrument A · Instrument B · period · frequency      │
│ [Source: LIVE Yahoo Finance]  (orange when using the sample) │
│ Period (o)1M (o)3M (o)6M (o)YTD (•)1Y   Metric [Base 100 ▼]  │
│ Series [x]ABNB [x]MAR [x]NDX                                  │
│ ┌──────────────────── 3-line chart ────────────────────────┐ │
│ └──────────────────────────────────────────────────────────┘ │
│ KPI table: return, gap vs index, vol, drawdown, corr, Sharpe │
│ Calculation assumptions                                       │
└──────────────────────────────────────────────────────────────┘
```

Interactions: choice of period, metric (base 100, cumulative performance, gap vs index) and displayed series. Explicit messages when the period is too short, when no series is selected, or when data is unavailable.

## 5. Architecture

`src/data` (acquisition, quality, pipeline), `src/analytics` (calculations), `src/app` (Dash), `tests/`, `scripts/`, `.github/workflows/`. Details in the README.

## 6. Backlog

GitHub Issues of the repository. Each Issue states the goal, acceptance criteria, developer, reviewer (a different person) and verifiable result. Initial content: [BACKLOG.md](BACKLOG.md).

## 7. Run and test

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
./scripts/check.sh       # ruff + pytest
./scripts/run_app.sh     # http://127.0.0.1:8050
```

## 8. Risks, dependencies, exclusions

| Risk | Mitigation |
|---|---|
| Yahoo unavailable or rate-limited (HTTP 429) | automatic fallback to the snapshot, shown in the terminal and the dashboard |
| `yfinance` output format changes | normalisation isolated in `yahoo_provider.py`, tested on a MultiIndex DataFrame |
| Git conflicts | one Issue = one short branch, pull before push, files assigned per Issue |

| Price index vs adjusted prices | limitation documented; results are read as an approximate comparison, not as total-return performance |

External dependencies: pandas, yfinance, dash, plotly, pytest, ruff.

Exclusions: no deployment, no containers, no Bloomberg, no currency conversion, no intraday data.
