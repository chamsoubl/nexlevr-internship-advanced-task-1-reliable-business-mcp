
import logging
import sys
import time
from functools import wraps
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Callable, ParamSpec, TypeVar

from business_mcp.security import RateLimitExceeded


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
LOG_DIR = PROJECT_ROOT / "logs"
LOG_FILE = LOG_DIR / "server.log"

# Create the logs directory
LOG_DIR.mkdir(parents=True, exist_ok=True)


# Configure the application logger
logger = logging.getLogger("business_mcp")
logger.setLevel(logging.INFO)
logger.propagate = False


# Avoid adding duplicate handlers
if not logger.handlers:

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console logging goes to stderr, not stdout
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setFormatter(formatter)

    # Save logs to a rotating file
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=1_000_000,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)


# Preserve function argument and return types
P = ParamSpec("P")
R = TypeVar("R")


def log_tool_call(func: Callable[P, R]) -> Callable[P, R]:
    """
    Log successful, rejected, and failed MCP tool calls.
    """

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:

        start_time = time.monotonic()
        tool_name = func.__name__

        logger.info(
            "REQUEST STARTED | tool=%s",
            tool_name,
        )

        try:
            result = func(*args, **kwargs)

        except RateLimitExceeded:
            duration = (time.monotonic() - start_time) * 1000

            logger.warning(
                "REQUEST REJECTED | reason=rate_limit | "
                "tool=%s | duration_ms=%.2f",
                tool_name,
                duration,
            )
            raise

        except Exception:
            duration = (time.monotonic() - start_time) * 1000

            logger.exception(
                "REQUEST FAILED | tool=%s | duration_ms=%.2f",
                tool_name,
                duration,
            )
            raise

        duration = (time.monotonic() - start_time) * 1000

        logger.info(
            "REQUEST SUCCEEDED | tool=%s | duration_ms=%.2f",
            tool_name,
            duration,
        )

        return result

    return wrapper
