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

## Versioning

Every merge into `main` runs [release.yml](.github/workflows/release.yml): the CI runs again, then [next_version.sh](scripts/next_version.sh) computes the next [SemVer](https://semver.org) version from the commits merged since the last tag. When there is a new version, the workflow creates an annotated tag and a GitHub Release.

| Commit on `main` (PR title) | Version change | Example |
|---|---|---|
| `feat!:` or `BREAKING CHANGE:` in the body | major | `v0.1.0` → `v1.0.0` |
| `feat:` | minor | `v0.1.0` → `v0.2.0` |
| `fix:` | patch | `v0.1.0` → `v0.1.1` |
| `docs:`, `ci:`, `test:`, `chore:` | none | no tag |

The workflow uses `fetch-depth: 0` because a default checkout only downloads the last commit: without the full history and the tags, the script could not find the last version or the commits merged since then.
