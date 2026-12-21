# MarketPulse SPS IF4: Airbnb and Marriott vs the NASDAQ-100

Python application that downloads, checks, aligns and compares **two stocks** (Airbnb `ABNB`, Marriott `MAR`) with **one benchmark index** (NASDAQ-100 `^NDX`) over one year, and shows the results in an interactive **Dash** dashboard.

- Project scope: [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md)
- Backlog: [docs/BACKLOG.md](docs/BACKLOG.md) and the GitHub Issues
- Team: [TEAM.md](TEAM.md), how to contribute: [CONTRIBUTING.md](CONTRIBUTING.md)

## Quick start (Linux, WSL or Codespaces)

```bash
git clone https://github.com/sacha54-jpg/ProjetFinalPythonGitLinuxSPS_IF4.git
cd ProjetFinalPythonGitLinuxSPS_IF4
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
ruff check .
```

Run commands for the terminal summary and the dashboard: coming with Issues #9 and #10.

## Architecture

```
src/
├── config.py      universe (NDX, ABNB, MAR), Yahoo symbols, period, assumptions
├── data/          acquisition, quality checks, pipeline
├── analytics/     alignment, base 100, returns, KPIs
└── app/           Dash dashboard
tests/             pytest tests, deterministic, no network
scripts/           helper scripts (checks, app launch, snapshot)
data/sample/       dated offline Yahoo snapshot
.github/           Issue and PR templates, CI workflows
```

## Data

| Canonical ticker | Yahoo symbol | Instrument | Listing venue |
|---|---|---|---|
| `ABNB` | `ABNB` | Airbnb, Inc. (Class A) | Nasdaq Global Select Market |
| `MAR` | `MAR` | Marriott International, Inc. (Class A) | Nasdaq Global Select Market |
| `NDX` | `^NDX` | NASDAQ-100 index | Nasdaq index |

Source: Yahoo Finance (`yfinance`), one rolling year, daily data. Details and limitations in the project scope.
