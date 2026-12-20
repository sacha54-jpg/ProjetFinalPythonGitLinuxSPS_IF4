# Contributing to MarketPulse SPS IF4

1. Start from an assigned Issue (goal, acceptance criteria, reviewer).
2. `git switch main && git pull`, then `git switch -c feature/issue-<n>-<topic>` (or `ci/`, `docs/`, `chore/`, `fix/`).
3. Small, meaningful commits in Conventional Commits format: `feat(data): ...`, `test(analytics): ...`, `fix(app): ...`.
4. `./scripts/check.sh` must pass before every `git push`.
5. Open a PR to `main`: title = Issue title, description with `Closes #<n>`, how to test, known limits.
6. Review by the assigned member (precise technical comment), fixes if requested, approval.
7. *Squash and merge* once CI is green, delete the branch, then `git switch main && git pull`.

Conflict: `git pull origin main` on your branch, resolve between `<<<<<<<`, `=======`, `>>>>>>>`, run `./scripts/check.sh` again, commit, push.


## Repository bootstrap (temporary exception)

The CI does not exist until Issue #4 is merged. During this bootstrap phase:
- the initial commit (`chore: initialize repository`) was pushed directly to the empty `main`, because a PR needs an existing base branch;
- PR #2 (scope) and the PR for #3 (skeleton) are merged after a manual review only, with `ruff check .` run locally for #3;
- once #4 is merged, `main` is protected: a PR, one approval and green `lint` and `test` checks are required for every change.