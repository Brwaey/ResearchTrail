import json
import logging

import pytest

from app.config import Settings
from app.runtime_logging import runtime_logging


@pytest.mark.parametrize(
    ("method", "path", "expected_route", "status", "error_code"),
    [
        ("GET", "/api/v1/health/live", "/api/v1/health/live", 200, None),
        (
            "GET",
            "/api/v1/records/00000000-0000-4000-8000-000000000001/context",
            "/api/v1/records/{record_id}/context",
            401,
            "unauthorized",
        ),
        ("GET", "/private-logging-marker", "unmatched", 404, "not_found"),
        ("POST", "/api/v1/records", "unmatched", 403, "origin_failed"),
    ],
)
def test_request_logs_only_safe_metadata(
    client, caplog, method, path, expected_route, status, error_code
):
    marker = "private-logging-marker"
    with caplog.at_level(logging.INFO, logger="yanji"):
        response = client.request(
            method,
            path,
            params={"query": marker},
            headers={"Origin": f"https://{marker}.invalid", "Authorization": f"Bearer {marker}"},
            json={"body": marker} if method == "POST" else None,
        )

    assert response.status_code == status
    (event,) = [record for record in caplog.records if record.msg == "http_request"]
    assert event.request_id == response.headers["X-Request-ID"]
    assert event.method == method
    assert event.route == expected_route
    assert event.status_code == status
    assert event.duration_ms >= 0
    if error_code:
        assert response.json()["error"]["code"] == error_code
        assert event.error_code == error_code
        assert response.json()["error"]["request_id"] == event.request_id
    assert marker not in repr(vars(event))
    assert "00000000-0000-4000-8000-000000000001" not in repr(vars(event))


def test_internal_error_logs_type_without_exception_message(app, client, caplog):
    marker = "internal-error-private-marker"

    @app.get("/logging-test-failure")
    def fail():
        raise RuntimeError(marker)

    with caplog.at_level(logging.INFO, logger="yanji"):
        response = client.get("/logging-test-failure")

    assert response.status_code == 500
    (event,) = [record for record in caplog.records if record.msg == "http_request"]
    error = response.json()["error"]
    assert error["code"] == "internal_error"
    assert event.request_id == error["request_id"] == response.headers["X-Request-ID"]
    assert event.levelno == logging.ERROR
    assert event.exception_type == "RuntimeError"
    assert marker not in repr(vars(event))
    assert marker not in response.text


def test_runtime_logging_writes_filtered_json_to_console_and_file(tmp_path, capsys):
    path = tmp_path / "logs" / "runtime.log"
    settings = Settings(log_path=str(path), log_level="WARNING")
    logger = logging.getLogger("yanji")
    old_handlers = list(logger.handlers)

    with runtime_logging(settings):
        logger.info("below_threshold")
        logger.warning(
            "http_request",
            extra={"request_id": "server-id", "status_code": 403, "client_body": "private-marker"},
        )

    assert logger.handlers == old_handlers
    payload = path.read_text(encoding="utf-8")
    assert payload == capsys.readouterr().err
    record = json.loads(payload)
    assert record["timestamp"].endswith("+00:00")
    assert record["event"] == "http_request"
    assert record["level"] == "WARNING"
    assert record["request_id"] == "server-id" and record["status_code"] == 403
    assert "private-marker" not in payload

    with runtime_logging(Settings(log_path="")):
        logger.info("terminal_only")

    assert json.loads(capsys.readouterr().err)["event"] == "terminal_only"
    assert path.read_text(encoding="utf-8") == payload
