
import logging

import pytest

from business_mcp.observability import log_tool_call
from business_mcp.security import RateLimitExceeded


def test_logs_successful_request(caplog, monkeypatch):
    """Successful calls should generate INFO logs."""

    monkeypatch.setattr(
        "business_mcp.observability.logger.propagate",
        True,
    )

    @log_tool_call
    def sample_tool():
        return {"success": True}

    with caplog.at_level(logging.INFO, logger="business_mcp"):
        result = sample_tool()

    assert result == {"success": True}

    messages = [record.getMessage() for record in caplog.records]

    assert any("REQUEST STARTED" in message for message in messages)
    assert any("REQUEST SUCCEEDED" in message for message in messages)


def test_logs_rate_limit_rejection(caplog, monkeypatch):
    """Rate-limit rejections should generate WARNING logs."""

    monkeypatch.setattr(
        "business_mcp.observability.logger.propagate",
        True,
    )

    @log_tool_call
    def limited_tool():
        raise RateLimitExceeded("Too many requests.")

    with caplog.at_level(logging.WARNING, logger="business_mcp"):
        with pytest.raises(RateLimitExceeded):
            limited_tool()

    assert any(
        record.levelno == logging.WARNING
        and "REQUEST REJECTED" in record.getMessage()
        for record in caplog.records
    )


def test_logs_unexpected_errors(caplog, monkeypatch):
    """Unexpected failures should generate ERROR logs."""

    monkeypatch.setattr(
        "business_mcp.observability.logger.propagate",
        True,
    )

    @log_tool_call
    def broken_tool():
        raise ValueError("Unexpected test error.")

    with caplog.at_level(logging.ERROR, logger="business_mcp"):
        with pytest.raises(ValueError):
            broken_tool()

    assert any(
        record.levelno == logging.ERROR
        and "REQUEST FAILED" in record.getMessage()
        for record in caplog.records
    )
