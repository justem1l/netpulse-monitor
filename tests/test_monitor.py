from unittest.mock import MagicMock, patch

import pytest
import requests

from app.monitor import check_dns, check_http, check_tcp, load_config, run_check


def test_load_config():
    cfg = load_config("config/targets.json")
    assert "targets" in cfg
    assert len(cfg["targets"]) >= 1


@patch("app.monitor.requests.get")
def test_check_http_success(mock_get):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_get.return_value = mock_resp

    ok, latency, detail = check_http("https://example.com")
    assert ok is True
    assert latency >= 0
    assert "status=200" in detail


@patch("app.monitor.requests.get")
def test_check_http_failure(mock_get):
    mock_get.side_effect = requests.Timeout("timed out")

    ok, latency, detail = check_http("https://example.com")
    assert ok is False
    assert latency >= 0
    assert "Timeout" in detail


@patch("app.monitor.socket.gethostbyname")
def test_check_dns_success(mock_dns):
    mock_dns.return_value = "93.184.216.34"

    ok, _, detail = check_dns("example.com")
    assert ok is True
    assert "93.184.216.34" in detail


@patch("app.monitor.socket.create_connection")
def test_check_tcp_success(mock_conn):
    mock_conn.return_value.__enter__.return_value = MagicMock()

    ok, _, detail = check_tcp("1.1.1.1", 53)
    assert ok is True
    assert "port=53" in detail


def test_run_check_invalid_type():
    with pytest.raises(ValueError):
        run_check({"name": "bad", "type": "icmp"})
