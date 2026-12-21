# Backlog (copy of the GitHub Issues)

Flow for every Issue: Issue → branch from an up-to-date `main` → commits → PR with "Closes #n" → review by another member → green CI → *Squash and merge* (title in Conventional Commits format) → `git pull` on `main`.

GitHub numbers Issues and Pull Requests together, so the Issue numbers below are not consecutive with the PRs.

| Issue | Title | Branch | Developer | Reviewer | Milestone | Depends on |
|---|---|---|---|---|---|---|
| #1 | `docs: add project scope and team` | `docs/issue-1-scope` | Pierre | Sacha | M0 | – |
| #3 | `chore: add repository skeleton` | `chore/issue-3-skeleton` | Pierre | Simon | M1 | #1 |
| #4 | `ci: add lint and test workflow` | `ci/issue-4-lint-tests` | Simon | Pierre | M1 | #3 |
| #5 | `feat: add Yahoo Finance provider` | `feature/issue-5-yahoo-provider` | Pierre | Simon | M2 | #4 |
| #6 | `feat: add data quality checks and offline sample` | `feature/issue-6-quality-sample` | Simon | Sacha | M2 | #4 |
| #7 | `feat: align series, base 100 and returns` | `feature/issue-7-analytics-3-series` | Sacha | Pierre | M2 | #4 |
| #8 | `feat: add relative performance and risk KPIs` | `feature/issue-8-kpi` | Simon | Pierre | M2 | #7 |
| #9 | `feat: add data pipeline with fallback and CLI` | `feature/issue-9-pipeline-cli` | Pierre | Sacha | M2 | #5, #6, #7, #8 |
| #10 | `feat: add Dash layout with three curves` | `feature/issue-10-dash-layout` | Sacha | Simon | M3 | #9 |
| #11 | `feat: add dashboard controls, KPI table and errors` | `feature/issue-11-dash-controls` | Sacha | Simon | M3 | #10 |
| #12 | `ci: add automatic SemVer tag and release` | `ci/issue-12-release` | Simon | Sacha | M4 | #4 and protected `main` |
| #13 | `docs: finalize README, evidence and v1.0.0` | `docs/issue-13-release-docs` | Sacha | Pierre | M4 | everything |

The details of each Issue (goal, acceptance criteria, files, verifiable result) are in the body of the GitHub Issue.
