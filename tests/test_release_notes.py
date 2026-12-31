"""A stable release lists every change since the previous stable release.

Each merge to develop tags a pre-release (vX.Y.Z-dev.N). PSR puts each commit
in the release of the first tag after it, so with PSR's default templates the
stable release lists only the commits since the last pre-release. The 0.3.0
changelog entry and GitHub Release notes were empty for this reason.

These tests run the pinned PSR with this project's own config and templates,
in a throwaway git repository with pre-release tags.
"""

import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / ".github" / "semantic-release" / "templates"

pytest.importorskip("semantic_release")
tomlkit = pytest.importorskip("tomlkit")

if shutil.which("git") is None:
    pytest.skip("git is not installed", allow_module_level=True)  # ty: ignore[too-many-positional-arguments]


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=repo, check=True, capture_output=True, text=True
    ).stdout


def _psr(repo: Path, *args: str) -> str:
    env = {
        **os.environ,
        # Wide output, so that rich does not wrap the release notes.
        "COLUMNS": "1000",
        "NO_COLOR": "1",
        "GH_TOKEN": "",
        "GITHUB_TOKEN": "",
    }
    result = subprocess.run(
        [sys.executable, "-m", "semantic_release", *args],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout + result.stderr


def _commit(repo: Path, message: str, tag: str | None = None) -> None:
    (repo / "log.txt").write_text(
        (repo / "log.txt").read_text() + message + "\n"
        if (repo / "log.txt").exists()
        else message + "\n"
    )
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", message)
    if tag:
        _git(repo, "tag", tag)


@pytest.fixture
def repo(tmp_path: Path, monkeypatch) -> Path:
    """A repository on main: v0.1.0, then two pre-releases, then a docs commit.

    It uses this project's [tool.semantic_release] config and templates. The
    build command and the uv.lock asset are left out: they need the project.
    """
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    _git(repo, "config", "user.name", "Test")
    _git(repo, "config", "user.email", "test@example.invalid")
    _git(repo, "config", "commit.gpgsign", "false")
    _git(repo, "config", "tag.gpgsign", "false")
    _git(repo, "remote", "add", "origin", "https://github.com/example/demo.git")

    psr = tomllib.loads((ROOT / "pyproject.toml").read_text())["tool"][
        "semantic_release"
    ]
    psr.pop("build_command", None)
    psr.pop("assets", None)
    pyproject = {
        "project": {"name": "demo", "version": "0.1.0"},
        "tool": {"semantic_release": psr},
    }
    (repo / "pyproject.toml").write_text(tomlkit.dumps(pyproject))
    shutil.copytree(TEMPLATES, repo / psr["changelog"]["template_dir"])
    flag = psr["changelog"]["insertion_flag"]
    (repo / "CHANGELOG.md").write_text(f"# Changelog\n\n{flag}\n")

    _commit(repo, "chore: initial commit", tag="v0.1.0")
    _commit(repo, "feat: add the alpha node", tag="v0.2.0-dev.1")
    _commit(repo, "fix: repair the beta socket", tag="v0.2.0-dev.2")
    _commit(repo, "docs: explain gamma")
    return repo


def _release_notes(repo: Path, tag: str) -> str:
    out = _psr(repo, "--noop", "changelog", "--post-to-release-tag", tag)
    marker = f"would have posted the following release notes for tag {tag}:"
    assert marker in out, out
    return out.split(marker, 1)[1].replace("\\[", "[")


def _section(changelog: str, tag: str) -> str:
    match = re.search(
        rf"^## {re.escape(tag)} .*?(?=^## |\Z)", changelog, re.MULTILINE | re.DOTALL
    )
    assert match, changelog
    return match.group(0)


def test_stable_changelog_entry_lists_the_prerelease_commits(repo):
    out = _psr(repo, "version", "--no-push", "--no-vcs-release")
    assert "0.2.0" in out
    entry = _section((repo / "CHANGELOG.md").read_text(), "v0.2.0")
    assert "Add the alpha node" in entry
    assert "Repair the beta socket" in entry
    assert "Explain gamma" in entry


def test_stable_release_notes_list_the_prerelease_commits(repo):
    _psr(repo, "version", "--no-push", "--no-vcs-release")
    notes = _release_notes(repo, "v0.2.0")
    assert "Add the alpha node" in notes
    assert "Repair the beta socket" in notes
    assert "Explain gamma" in notes
    assert "compare/v0.1.0...v0.2.0" in notes


def test_prerelease_notes_list_only_their_own_commits(repo):
    notes = _release_notes(repo, "v0.2.0-dev.2")
    assert "Repair the beta socket" in notes
    assert "Add the alpha node" not in notes
    assert "compare/v0.2.0-dev.1...v0.2.0-dev.2" in notes


def test_the_test_runs_the_psr_that_the_release_workflow_installs():
    """The dev dependency and release.yml must pin the same PSR and GitPython."""
    workflow = yaml.safe_load(
        (ROOT / ".github" / "workflows" / "release.yml").read_text()
    )
    run = next(
        step["run"]
        for job in workflow["jobs"].values()
        for step in job["steps"]
        if step.get("id") == "psr"
    )
    dev = tomllib.loads((ROOT / "pyproject.toml").read_text())["dependency-groups"][
        "dev"
    ]
    for pin in ("python-semantic-release==", "gitpython<"):
        (workflow_pin,) = re.findall(rf'"({re.escape(pin)}[^"]+)"', run)
        assert workflow_pin in dev, (workflow_pin, dev)
