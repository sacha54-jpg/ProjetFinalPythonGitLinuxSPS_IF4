"""Tests of scripts/next_version.sh, with temporary Git repositories."""

import os
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "next_version.sh"


def call(function: str, *args: str, stdin: str = "") -> str:
    """Source the script and call one of its functions."""
    command = ["bash", "-c", 'source "$1"; shift; "$@"', "bash", str(SCRIPT), function, *args]
    result = subprocess.run(command, input=stdin, check=True, capture_output=True, text=True)
    return result.stdout.strip()


class Repository:
    """Small Git repository with empty commits."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.git("init", "--quiet")

    def git(self, *args: str) -> None:
        identity = ("-c", "user.name=Test", "-c", "user.email=test@example.com")
        subprocess.run(["git", *identity, *args], cwd=self.path, check=True, capture_output=True)

    def commit(self, title: str) -> None:
        self.git("commit", "--quiet", "--allow-empty", "-m", title)

    def github_output(self) -> str:
        """Run the script like GitHub Actions and return what it writes to GITHUB_OUTPUT."""
        output = self.path / "github_output"
        output.write_text("")
        env = {**os.environ, "GITHUB_OUTPUT": str(output)}
        subprocess.run(
            ["bash", str(SCRIPT)], cwd=self.path, env=env, check=True, capture_output=True
        )
        return output.read_text().strip()


@pytest.mark.parametrize(
    ("messages", "expected"),
    [
        ("feat!: change the data format", "major"),
        ("feat(data)!: change the data format", "major"),
        ("fix: rename a column\n\nBREAKING CHANGE: the old name is removed", "major"),
        ("feat(app): add chart", "minor"),
        ("fix: a\nfeat: b", "minor"),
        ("fix: handle empty data", "patch"),
        ("docs: update README\nci: add workflow", "none"),
        ("feature without the conventional format", "none"),
    ],
)
def test_bump_type(messages, expected):
    assert call("bump_type", stdin=messages) == expected


@pytest.mark.parametrize(
    ("bump", "expected"), [("major", "v2.0.0"), ("minor", "v1.5.0"), ("patch", "v1.4.3")]
)
def test_next_version(bump, expected):
    assert call("next_version", "v1.4.2", bump) == expected


def test_first_version_without_any_tag(tmp_path):
    repo = Repository(tmp_path)
    repo.commit("feat: first feature (#1)")
    repo.commit("ci: add release workflow (#2)")
    assert repo.github_output() == "next=v0.1.0"


def test_only_commits_since_the_highest_tag_count(tmp_path):
    repo = Repository(tmp_path)
    repo.commit("feat: old feature (#1)")
    repo.git("tag", "-a", "v1.9.0", "-m", "Release v1.9.0")
    repo.git("tag", "-a", "v1.10.0", "-m", "Release v1.10.0")
    repo.commit("fix: handle empty data (#2)")
    assert repo.github_output() == "next=v1.10.1"


def test_no_release_without_feat_or_fix(tmp_path):
    repo = Repository(tmp_path)
    repo.commit("feat: old feature (#1)")
    repo.git("tag", "-a", "v0.1.0", "-m", "Release v0.1.0")
    repo.commit("docs: update README (#2)")
    assert repo.github_output() == ""
