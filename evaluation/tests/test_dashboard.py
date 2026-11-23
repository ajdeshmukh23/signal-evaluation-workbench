"""Results dashboard tests (issue #14)."""
import json
import re
import shutil
import subprocess

import numpy as np
import pandas as pd
import pytest

from signal_eval import dashboard, run
from test_run import SYM, config, write_cache


@pytest.fixture
def evaluated(tmp_path):
    write_cache(tmp_path)
    return run.evaluate(config(), offline=True, raw_dir=tmp_path, keep_series=True)


def embedded(html):
    return json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', html, re.S).group(1))


def test_daily_takes_last_value_of_each_day():
    idx = pd.date_range("2024-01-01", periods=48, freq="1h", tz="UTC")
    s = pd.Series(np.arange(48.0), index=idx)
    assert run.daily(s) == [23.0, 47.0]


def test_series_do_not_change_result_hash(tmp_path, evaluated):
    plain = run.evaluate(config(), offline=True, raw_dir=tmp_path)
    assert "series" not in plain and plain["result_sha256"] == evaluated["result_sha256"]


def test_series_end_at_final_equity(evaluated):
    ser = evaluated["series"][SYM]
    assert len(ser["dates"]) == len(ser["close"]) == 60          # Jan + Feb 2024
    for strategy, per in evaluated["symbols"][SYM]["results"].items():
        for cost, m in per.items():
            eq = ser["equity"][strategy][cost]
            assert len(eq) == 60
            assert eq[-1] == pytest.approx(1 + m["net_return"], rel=1e-5)


def test_embedded_data_matches_results(evaluated):
    series = evaluated.pop("series")
    data = embedded(dashboard.build(evaluated, series))
    assert data["result_sha256"] == evaluated["result_sha256"]
    assert data["symbols"][SYM]["results"] == json.loads(json.dumps(evaluated["symbols"][SYM]["results"]))
    assert data["series"] == series


def test_nan_becomes_null(evaluated):
    series = evaluated.pop("series")
    evaluated["symbols"][SYM]["results"]["buy_and_hold"]["1x"]["sharpe"] = float("nan")
    html = dashboard.build(evaluated, series)
    assert embedded(html)["symbols"][SYM]["results"]["buy_and_hold"]["1x"]["sharpe"] is None
    assert "NaN" not in html


def test_page_is_self_contained(evaluated):
    html = dashboard.build(evaluated, evaluated.pop("series"))
    assert not re.search(r'<script[^>]+src=|<link[^>]+href=|@import|https?://(?!www\.w3\.org/2000/svg)', html)


def test_script_closing_tag_in_data_is_escaped(evaluated):
    series = evaluated.pop("series")
    evaluated["config"]["name"] = "x</script><script>alert(1)</script>"
    html = dashboard.build(evaluated, series)
    assert html.count("</script>") == 2                         # data block and main script only
    assert embedded(html)["name"] == evaluated["config"]["name"]


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_page_script_parses(tmp_path, evaluated):
    html = dashboard.build(evaluated, evaluated.pop("series"))
    js = re.findall(r"<script>(.*?)</script>", html, re.S)
    assert len(js) == 1
    path = tmp_path / "page.js"
    path.write_text(js[0])
    out = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr


def test_cli_writes_dashboard_and_series(tmp_path):
    write_cache(tmp_path)
    cfg = tmp_path / "cfg.json"
    cfg.write_text(json.dumps(config()))
    out = tmp_path / "out"
    assert run.main([str(cfg), "--offline", "--data-dir", str(tmp_path), "--out", str(out)]) == 0
    assert "series" not in json.loads((out / "results.json").read_text())
    assert embedded((out / "dashboard.html").read_text())["name"] == "unit"
    # rebuild from saved files with the standalone command
    (out / "dashboard.html").unlink()
    assert dashboard.main([str(out)]) == 0 and (out / "dashboard.html").exists()
    # verify mode does not rewrite outputs
    before = (out / "results.json").read_text()
    assert run.main([str(cfg), "--offline", "--data-dir", str(tmp_path), "--out", str(out), "--verify"]) == 0
    assert (out / "results.json").read_text() == before


def test_dashboard_cli_errors(tmp_path):
    assert dashboard.main([]) == 2
    assert dashboard.main([str(tmp_path)]) == 2
