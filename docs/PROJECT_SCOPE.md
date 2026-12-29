# MarketPulse SPS IF4 · Final project scope

| Item | Details |
|---|---|
| Group | SPS IF4 |
| Repository | [ProjetFinalPythonGitLinuxSPS_IF4](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4) |
| Team lead | Pierre RANCON (@Pierre-gfp) |
| Members | Pierre RANCON (@Pierre-gfp), Sacha AUDOUY (@sacha54-jpg), Simon PRIHNENKO (@simprih) |
| Validation | The instructor validated the universe in the group assignment list. |
| Delivery | Data pipeline, analytics, terminal summary and interactive dashboard implemented. [Issue #13](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/issues/13) covers reproducibility and the target release `v1.0.0`. |

## Financial question and audience

Over a year, did Airbnb and Marriott outperform the NASDAQ-100? How did their volatility and maximum losses from previous peaks compare?
Students and junior analysts can compare an online accommodation platform with a hotel operator using the same index, trading dates and risk measures.

## Universe and data

| Role | Instrument | Internal ticker | Yahoo symbol | Venue or provider |
|---|---|---|---|---|
| Benchmark | NASDAQ-100 price index | `NDX` | `^NDX` | Nasdaq |
| Stock A | Airbnb, Inc. (Class A) | `ABNB` | `ABNB` | Nasdaq Global Select Market |
| Stock B | Marriott International, Inc. (Class A) | `MAR` | `MAR` | Nasdaq Global Select Market |

The stocks trade in USD. The index is quoted in points. Base 100 puts all three on the same scale.
The project excludes AAPL, which was used in the labs.

- The Yahoo Finance provider requests one year of daily observations. Both providers use the same [schema](../src/data/schema.py).
- The pipeline removes duplicate date/ticker pairs, rows without an adjusted close and rows with non-positive prices. It counts rejected rows and aligns all three series on common dates without filling gaps.
- If a provider request fails, the pipeline switches all three series to the [dated snapshot](../data/sample/README.md). The terminal and dashboard identify the actual source.

## Delivered features

| Area | How to verify it |
|---|---|
| Terminal summary | Run `python src/main.py --source sample`. Check the source, period, frequency, common date count and three KPI rows. |
| Chart | Run `MARKETPULSE_SOURCE=sample ./scripts/run_app.sh`. Check the base 100, cumulative return and gap views. Gap mode compares each selected stock with NDX. |
| Controls | Choose 1M, 3M, 6M, YTD or 1Y. The chart and KPI table use that window. Series selection only changes the chart. |
| Risk indicators | Compare period return, gap, annualised volatility, maximum drawdown, correlation to NDX and Sharpe. The [README](../README.md#calculations) defines each calculation. |
| Edge cases | Deselect all series to see a warning. The app also reports insufficient dates and data loading errors. |
| Quality and delivery | Run `./scripts/check.sh` for Ruff and the offline tests. GitHub Actions checks pull requests and computes a release version after a merge into `main`. |

## Assumptions and limits

- Returns use adjusted closes and a base of 100 at the first common close of the period. YTD excludes the move into the first January close.
- Volatility and Sharpe use 252 trading days per year. The risk-free rate is zero. Short windows make both estimates sensitive to individual days.
- NDX excludes ordinary dividends. Marriott's adjusted prices include them, which can increase its measured gap against NDX.
- During US trading hours, the latest Yahoo value may change before the close. The included CSV keeps the example reproducible.

The project covers daily analysis with a local dashboard. Intraday analysis, currency conversion, Bloomberg access, containers and deployment are outside the scope.

## Project history

The [initial scope](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/blob/874df9d/docs/PROJECT_SCOPE.md) and [backlog](BACKLOG.md) record the original plan.
The [contribution record](EVIDENCE.md) links to the team’s pull requests, technical reviews, CI results and release history.
