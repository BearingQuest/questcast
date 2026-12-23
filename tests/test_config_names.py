"""QuestCast 4: only QC_POST_* names, ~/QuestCast and ~/.qc_post_env are read.
HOME is always a temporary directory (conftest.isolated)."""

import os
import sys
from pathlib import Path

import pytest

from questcast import cli, config


@pytest.fixture
def home(tmp_path):
    path = tmp_path / "home"
    path.mkdir()
    return path


@pytest.fixture
def defaults(monkeypatch):
    """No path override variables, so the default locations decide."""
    monkeypatch.delenv("QC_POST_DATA_DIR")
    monkeypatch.delenv("QC_POST_ENV_FILE")


def run_cli(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["qc", *args])
    cli.main()


# ---------------------------------------------------------------------------
# Only QC_POST_* is read
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("name", config.SETTING_NAMES)
def test_setting_reads_the_qc_post_name(monkeypatch, name):
    monkeypatch.delenv(f"QC_POST_{name}", raising=False)  # conftest sets two of them
    assert config.setting(name) is None

    monkeypatch.setenv(f"QC_POST_{name}", "new")
    assert config.setting(name) == "new"


def test_an_empty_new_name_still_counts_as_set(monkeypatch):
    monkeypatch.setenv("QC_POST_PROVIDER", "")
    assert config.setting("PROVIDER") == ""


def test_default_locations_are_the_new_ones(home, defaults):
    assert config.data_dir() == home / "QuestCast"
    assert config.env_file() == home / ".qc_post_env"
    assert not (home / "QuestCast").exists()  # nothing created


def test_overrides_win(monkeypatch, home, defaults):
    monkeypatch.setenv("QC_POST_DATA_DIR", "/new/data")
    monkeypatch.setenv("QC_POST_ENV_FILE", "/new/env")

    assert config.data_dir() == Path("/new/data")
    assert config.env_file() == Path("/new/env")


def test_new_file_values_load_and_the_shell_still_wins(monkeypatch, tmp_path):
    env_file = tmp_path / "my.env"
    env_file.write_text("QC_POST_PROVIDER=anthropic\nQC_POST_SEARCH=rss\n")
    monkeypatch.setenv("QC_POST_ENV_FILE", str(env_file))
    monkeypatch.setenv("QC_POST_PROVIDER", "groq")
    monkeypatch.setenv("QC_POST_SEARCH", "x")  # registered, so monkeypatch restores it
    monkeypatch.delenv("QC_POST_SEARCH")

    config.load_env_file()

    assert config.provider_setting() == "groq"
    assert config.search_setting() == "rss"


def test_env_file_location_cannot_be_set_inside_the_file(monkeypatch, home, defaults):
    (home / ".qc_post_env").write_text(f"QC_POST_ENV_FILE={home / 'a'}\n")

    config.load_env_file()

    assert config.env_file() == home / ".qc_post_env"
    assert "QC_POST_ENV_FILE" not in os.environ


def test_new_names_alone_run_quietly(monkeypatch, home, defaults, profile_file, capsys):
    (home / "QuestCast").mkdir()
    (home / "QuestCast" / "author_profile.md").write_text(profile_file.read_text())
    (home / ".qc_post_env").write_text("")

    run_cli(monkeypatch, "--list-topics")

    assert capsys.readouterr().err == ""


# ---------------------------------------------------------------------------
# Path display
# ---------------------------------------------------------------------------


def test_shown_strips_control_characters_and_abbreviates_home(home):
    assert config.shown(home / "QuestCast") == "~/QuestCast"
    assert config.shown(home) == "~"
    dirty = config.shown(Path("/a/\x1b[31mb\nc\u2028d\u2029e\x85f"))
    assert not config.CONTROL_CHARS.search(dirty)
    assert dirty == "/a/ [31mb c d e f"
