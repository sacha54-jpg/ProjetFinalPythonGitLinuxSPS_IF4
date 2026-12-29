# MarketPulse SPS IF4 · Project evidence

[Repository](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4) · [Scope](PROJECT_SCOPE.md) · [Team](../TEAM.md) · [Issues](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/issues?q=is%3Aissue) · [Releases](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/releases)

## From a requirement to a working feature

[Issue #11](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/issues/11) required a period selector and a KPI table that updates with the chart.
[PR #23](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/23) contains the implementation, tests and a dashboard screenshot.
[Simon's review](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/23#discussion_r5089414503) identified the effect of short periods on annualised estimates.
The [dashboard](../src/app/dashboard.py) explains this below the table and [test_dashboard.py](../tests/test_dashboard.py) checks that the note appears there.

- **CI status for the merge.** [Run 52594695080](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/actions/runs/52594695080) passed lint, tests, version calculation and tagging on [671fc5a](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/commit/671fc5a7b57e178c729705413d345584d8d8094b). The workflow published [v0.3.0](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/releases/tag/v0.3.0).
- **Final submission.** [Issue #13](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/issues/13) tracks the clean installation, documentation and target version `v1.0.0`. See the [CI runs](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/actions/workflows/ci.yml) and [release runs](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/actions/workflows/release.yml) for the status of each commit.

## Reproduce the comparison

In an empty directory with Git, Bash and Python 3.12, run the following commands. The first launch requests Yahoo prices and reports any fallback.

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

Open [http://127.0.0.1:8050](http://127.0.0.1:8050), record the source and stop the server with **Ctrl+C**. Then run the offline check.

```bash
python src/main.py --source sample
MARKETPULSE_SOURCE=sample ./scripts/run_app.sh
```

Refresh the page. Check for **OFFLINE SAMPLE**, all three series and the [reference values](../README.md#reproduce-the-offline-example).
Switch from 1Y to 1M. The chart should change from 251 to 22 dates and the NDX Sharpe from 0.49 to 2.90.
The 1M estimate uses 21 daily returns. Stop the server with **Ctrl+C**.

## Individual contributions

### Sacha AUDOUY (@sacha54-jpg)

| Pull requests | Review comments on teammates' work |
|---|---|
| [#17 · Alignment, base 100 and returns](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/17) | [#2 · Backlog numbering, dividends and initial CI](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/2#pullrequestreview-6431079402) |
| [#22 · Dashboard and chart](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/22) | [#19 · Dates common to all three series](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/19#discussion_r5062967652) |
| [#23 · Controls, KPI table and warnings](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/23) | [#20 · First release after a CI commit](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/20#discussion_r5084641184) |
| [#24 · Final documentation and release](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/24) | [#21 · Fallback when one ticker fails](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/21#discussion_r5084603588) |

### Pierre RANCON (@Pierre-gfp)

| Pull requests | Review comments on teammates' work |
|---|---|
| [#2 · Project scope and team](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/2) | [#15 · Pin Ruff in CI](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/15#discussion_r5059785287) |
| [#14 · Repository skeleton](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/14) | [#17 · Starting price for YTD](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/17#discussion_r5061239139) |
| [#16 · Yahoo Finance provider](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/16) | [#18 · Risk-free rate in the Sharpe ratio](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/18#discussion_r5065583090) |
| [#21 · Data pipeline, fallback and CLI](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/21) | [#24 · Dashboard screenshot in the README](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/24#discussion_r5092097869) |

### Simon PRIHNENKO (@simprih)

| Pull requests | Review comments on teammates' work |
|---|---|
| [#15 · CI and check script](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/15) | [#14 · Reproducible dependency versions](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/14#discussion_r5056361775) |
| [#18 · KPIs and risk](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/18) | [#16 · Missing Yahoo columns](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/16#discussion_r5062684674) |
| [#19 · Data quality and snapshot](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/19) | [#22 · Bind to localhost by default](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/22#discussion_r5086759618) |
| [#20 · Automatic versioning](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/20) | [#23 · Short periods and risk estimates](https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4/pull/23#discussion_r5089414503) |
