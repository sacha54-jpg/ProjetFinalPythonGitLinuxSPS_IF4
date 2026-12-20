# Backlog (copy of the GitHub Issues)

Flow for every Issue: Issue → branch from an up-to-date `main` → commits → PR with "Closes #n" → review by another member → green CI → *Squash and merge* (title in Conventional Commits format) → `git pull` on `main`.

| # | Issue / PR title | Branch | Developer | Reviewer | Milestone | Depends on |
|---|---|---|---|---|---|---|
| 1 | `docs: add project scope and team` | `docs/issue-1-scope` | Pierre | Sacha | M0 | universe validation |
| 2 | `chore: add repository skeleton` | `chore/issue-2-skeleton` | Pierre | Simon | M1 | 1 |
| 3 | `ci: add lint and test workflow` | `ci/issue-3-lint-tests` | Simon | Pierre | M1 | 2 |
| 4 | `feat: add Yahoo Finance provider` | `feature/issue-4-yahoo-provider` | Pierre | Simon | M2 | 3 |
| 5 | `feat: add data quality checks and offline sample` | `feature/issue-5-quality-sample` | Simon | Sacha | M2 | 3 |
| 6 | `feat: align series, base 100 and returns` | `feature/issue-6-analytics-3-series` | Sacha | Pierre | M2 | 3 |
| 7 | `feat: add relative performance and risk KPIs` | `feature/issue-7-kpi` | Simon | Pierre | M2 | 6 |
| 8 | `feat: add data pipeline with fallback and CLI` | `feature/issue-8-pipeline-cli` | Pierre | Sacha | M2 | 4, 5, 6, 7 |
| 9 | `feat: add Dash layout with three curves` | `feature/issue-9-dash-layout` | Sacha | Simon | M3 | 8 |
| 10 | `feat: add dashboard controls, KPI table and errors` | `feature/issue-10-dash-controls` | Sacha | Simon | M3 | 9 |
| 11 | `ci: add automatic SemVer tag and release` | `ci/issue-11-release` | Simon | Sacha | M4 | 3 and protected `main` |
| 12 | `docs: finalize README, evidence and v1.0.0` | `docs/issue-12-release-docs` | Sacha | Pierre | M4 | everything |

The details of each Issue (goal, acceptance criteria, files, verifiable result) are in the body of the GitHub Issue.
