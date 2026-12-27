"""Tests of scripts/next_version.sh in a temporary Git repository."""

import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "next_version.sh"


class Repository:
    """Small Git repository with empty commits."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.run("git", "init", "--quiet")

    def run(self, *command: str) -> str:
        result = subprocess.run(command, cwd=self.path, check=True, capture_output=True, text=True)
        return result.stdout.strip()

    def commit(self, title: str) -> None:
        identity = ("-c", "user.name=Test", "-c", "user.email=test@example.com")
        self.run("git", *identity, "commit", "--quiet", "--allow-empty", "-m", title)

    def tag(self, name: str) -> None:
        self.run("git", "-c", "tag.gpgSign=false", "tag", name)

    def next_version(self) -> str:
        return self.run("bash", str(SCRIPT))


@pytest.fixture
def repository(tmp_path):
    """Repository whose last version is v1.2.3."""
    repo = Repository(tmp_path)
    repo.commit("chore: initialize repository")
    repo.tag("v1.2.3")
    return repo


@pytest.mark.parametrize(
    ("title", "expected"),
    [
        ("feat: add chart (#1)", "v1.3.0"),
        ("feat(app): add chart (#1)", "v1.3.0"),
        ("fix: handle empty data (#1)", "v1.2.4"),
        ("feat!: change the data format (#1)", "v2.0.0"),
        ("feat(data)!: change the data format (#1)", "v2.0.0"),
        ("docs: update README (#1)", ""),
        ("ci: add workflow (#1)", ""),
        ("feature without the conventional format", ""),
    ],
)
def test_bump_depends_on_the_commit_type(repository, title, expected):
    repository.commit(title)
    assert repository.next_version() == expected


def test_highest_bump_wins(repository):
    repository.commit("feat: add chart (#1)")
    repository.commit("fix: handle empty data (#2)")
    repository.commit("docs: update README (#3)")
    assert repository.next_version() == "v1.3.0"


def test_no_new_commit_gives_no_tag(repository):
    assert repository.next_version() == ""


def test_versions_are_compared_as_numbers(repository):
    repository.tag("v1.10.0")
    repository.tag("v1.9.0")
    repository.commit("fix: handle empty data (#1)")
    assert repository.next_version() == "v1.10.1"


def test_first_version_without_any_tag(tmp_path):
    repo = Repository(tmp_path)
    repo.commit("feat: first feature (#1)")
    assert repo.next_version() == "v0.1.0"
