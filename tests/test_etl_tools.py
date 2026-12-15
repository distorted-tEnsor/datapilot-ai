import pandas as pd
import pytest
import requests

from utils import etl_tools
from utils.etl_tools import ETLTools


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        pass

    def json(self):
        return self.payload


@pytest.fixture
def tools(tmp_path, monkeypatch):
    monkeypatch.setattr(etl_tools, "PROJECT_ROOT", str(tmp_path))
    return ETLTools()


@pytest.mark.parametrize("fmt, reader", [
    ("csv", pd.read_csv),
    ("json", lambda p: pd.read_json(p, lines=True)),
    ("parquet", pd.read_parquet),
])
def test_extract_load_writes_each_format(tools, tmp_path, monkeypatch, fmt, reader):
    payload = {"results": [{"name": "bulbasaur", "url": "u1"}, {"name": "ivysaur", "url": "u2"}]}
    monkeypatch.setattr(etl_tools.requests, "get", lambda url, timeout: FakeResponse(payload))

    message = tools.extract_load("https://api.example.com", "data/extract", fmt)

    out = tmp_path / "data" / "extract" / f"extracted_data.{fmt}"
    assert "successfully" in message
    assert list(reader(out)["name"]) == ["bulbasaur", "ivysaur"]


def test_extract_load_accepts_plain_list(tools, tmp_path, monkeypatch):
    monkeypatch.setattr(etl_tools.requests, "get", lambda url, timeout: FakeResponse([{"a": 1}]))
    assert "successfully" in tools.extract_load("https://x", "out", "csv")


def test_extract_load_rejects_unknown_format(tools):
    assert "Unsupported format" in tools.extract_load("https://x", "out", "xml")


def test_extract_load_reports_http_errors(tools, monkeypatch):
    def boom(url, timeout):
        raise requests.exceptions.ConnectionError("network down")
    monkeypatch.setattr(etl_tools.requests, "get", boom)
    assert "Failed to extract data" in tools.extract_load("https://x", "out", "csv")


def test_transform_load_context_returns_preview(tools, tmp_path):
    pd.DataFrame({"x": range(10)}).to_csv(tmp_path / "in.csv", index=False)
    preview = tools.transform_load_context("in.csv")
    assert "x" in preview and len(preview.splitlines()) == 4  # header + 3 rows


def test_transform_load_context_missing_file(tools):
    assert "File not found" in tools.transform_load_context("nope.csv")


def test_execute_code_runs_in_project_root(tools, tmp_path):
    result = tools.execute_code("open('made.txt', 'w').write('ok')")
    assert result.startswith("Code executed successfully")
    assert (tmp_path / "made.txt").read_text() == "ok"


def test_execute_code_reports_errors(tools):
    assert "ZeroDivisionError" in tools.execute_code("1/0")


def test_execute_code_times_out(tools, monkeypatch):
    monkeypatch.setattr(etl_tools, "CODE_EXECUTION_TIMEOUT_SEC", 1)
    assert "timed out" in tools.execute_code("while True: pass")
