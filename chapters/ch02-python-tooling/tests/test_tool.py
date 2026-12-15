import json

import pytest

from spoke_tool import catalog
from spoke_tool.cli import BAD_CONFIG, NOT_FOUND, OK, main
from spoke_tool.settings import Settings, SettingsError


def test_settings_default_to_the_shared_database():
    s = Settings.from_env({})
    assert s.db.name == "spoke.db" and s.max_results == 5


@pytest.mark.parametrize(
    "env, msg",
    [
        ({"SPOKE_DB": "/nope.db"}, "does not exist"),
        ({"SPOKE_MAX_RESULTS": "ten"}, "whole number"),
        ({"SPOKE_MAX_RESULTS": "500"}, "between 1 and 50"),
    ],
)
def test_bad_settings_fail_at_startup_with_a_clear_message(env, msg):
    with pytest.raises(SettingsError, match=msg):
        Settings.from_env(env)


def test_lookup_is_case_insensitive_and_typed():
    with catalog.connect(Settings.from_env({})) as con:
        p = catalog.get(con, "bk-drift-grx")
    assert p == catalog.Product("BK-DRIFT-GRX", "Drift GRX", "bike:gravel", 1999.0)


def test_the_database_is_opened_read_only():
    import sqlite3

    with catalog.connect(Settings.from_env({})) as con, pytest.raises(sqlite3.OperationalError):
        con.execute("DELETE FROM products")


def test_exit_codes_and_streams(capsys):
    assert main(["price", "BK-DRIFT-GRX"]) == OK
    out, err = capsys.readouterr()
    assert "1,999.00" in out and err == ""
    assert main(["price", "NOPE"]) == NOT_FOUND
    out, err = capsys.readouterr()
    assert out == "" and "NOPE" in err


def test_json_output_is_parseable_and_respects_the_limit(monkeypatch, capsys):
    monkeypatch.setenv("SPOKE_MAX_RESULTS", "3")
    assert main(["--json", "search", "gravel"]) == OK
    rows = json.loads(capsys.readouterr().out)
    assert len(rows) == 3 and all("gravel" in (r["name"] + r["category"]).lower() for r in rows)
    assert [r["price_usd"] for r in rows] == sorted(r["price_usd"] for r in rows)


def test_bad_config_exits_2(monkeypatch, capsys):
    monkeypatch.setenv("SPOKE_DB", "/nope.db")
    assert main(["price", "X"]) == BAD_CONFIG
    assert "config error" in capsys.readouterr().err
