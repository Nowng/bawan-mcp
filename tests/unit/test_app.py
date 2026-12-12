"""Unit tests for the app entrypoint (argparse, dotenv, main exit codes)."""

import sys

import pytest

from bawan.platform import app as app_mod


def test_parse_args_defaults():
    ns = app_mod.parse_args([])
    assert ns.transport == "stdio"
    assert ns.host == "127.0.0.1"
    assert ns.port == 8003


def test_load_env_file_missing_is_no_op(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert app_mod.load_env_file() is None


def test_main_exits_1_when_build_server_raises(monkeypatch):
    def boom():
        raise RuntimeError("config broken")

    monkeypatch.setattr(app_mod, "build_server", boom)
    with pytest.raises(SystemExit) as ei:
        app_mod.main([])
    assert ei.value.code == 1