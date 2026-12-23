"""qc --version: the installed package's version, with nothing read, made or written."""

import os
import sys
import tomllib
from importlib import metadata
from pathlib import Path

import pytest

from questcast import cli
from tests import _proc

ROOT = Path(__file__).resolve().parent.parent


def run_version(monkeypatch, capsys, *args):
    """Run qc with the given flags; return (exit code, stdout, stderr)."""
    monkeypatch.setattr(sys, "argv", ["qc", *args])
    with pytest.raises(SystemExit) as exc:
        cli.main()
    captured = capsys.readouterr()
    return exc.value.code, captured.out, captured.err


def test_the_output_is_the_version_in_pyproject(monkeypatch, capsys):
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))

    code, out, err = run_version(monkeypatch, capsys, "--version")

    assert (code, err) == (0, "")
    assert out == f"questcast {pyproject['project']['version']}\n"


def test_the_version_comes_from_the_package_metadata(monkeypatch, capsys):
    monkeypatch.setattr(cli.metadata, "version", lambda name: "9.9.9")

    code, out, err = run_version(monkeypatch, capsys, "--version")

    assert (code, out, err) == (0, "questcast 9.9.9\n", "")


def test_a_clone_that_is_not_installed_still_answers(monkeypatch, capsys):
    def missing(name):
        raise metadata.PackageNotFoundError(name)

    monkeypatch.setattr(cli.metadata, "version", missing)

    code, out, err = run_version(monkeypatch, capsys, "--version")

    assert (code, out, err) == (0, "questcast unknown (not installed)\n", "")


def test_nothing_is_created_and_no_profile_or_key_is_needed(monkeypatch, tmp_path, capsys):
    data = tmp_path / "not-yet"  # the isolated fixture's tmp_path itself already exists
    monkeypatch.setenv("QC_POST_DATA_DIR", str(data))
    monkeypatch.setenv("QC_POST_ENV_FILE", str(tmp_path / "no.env"))
    before = sorted(tmp_path.iterdir())

    code, out, _ = run_version(monkeypatch, capsys, "--version")

    assert code == 0
    assert out.startswith("questcast ")
    assert not data.exists()  # no data folder, so no run log or history either
    assert sorted(tmp_path.iterdir()) == before


def test_an_abbreviation_is_rejected(monkeypatch, capsys):
    code, out, err = run_version(monkeypatch, capsys, "--vers")

    assert code == 2
    assert out == ""
    assert "unrecognized arguments: --vers" in err


def test_the_shim_prints_it_too(tmp_path):
    data = tmp_path / "not-yet"
    env = {**os.environ, "HOME": str(tmp_path), "QC_POST_DATA_DIR": str(data)}
    env.pop("QC_POST_ENV_FILE", None)

    done = _proc.run(
        [sys.executable, str(ROOT / "daily_post.py"), "--version"],
        capture_output=True,
        text=True,
        timeout=30,
        env=env,
        cwd=tmp_path,
    )

    assert done.returncode == 0
    assert done.stdout.startswith("questcast ")
    assert done.stderr == ""
    assert not data.exists()
