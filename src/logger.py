import json
import logging
from pathlib import Path


# ---------------------------------------------------------
# Log file configuration
# ---------------------------------------------------------

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "agent.log"


# ---------------------------------------------------------
# Logger configuration
# ---------------------------------------------------------

logger = logging.getLogger("aster_row_agent")
logger.setLevel(logging.INFO)

if not logger.handlers:

    file_handler = logging.FileHandler(
        LOG_FILE,
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    file_handler.setFormatter(formatter)

    logger.addHandler(file_handler)


# ---------------------------------------------------------
# Structured event logger
# ---------------------------------------------------------

def log_event(event, **details):
    """
    Write a structured event to the agent log.

    Sensitive customer information must NOT be logged.
    """

    record = {
        "event": event,
        **details,
    }

    logger.info(json.dumps(record))


# ---------------------------------------------------------
# Convenience functions
# ---------------------------------------------------------

def log_safety_check(safe, reason=None):
    log_event(
        "safety_check",
        safe=safe,
        reason=reason,
    )


def log_rag_retrieval(query, results):
    log_event(
        "rag_retrieval",
        query=query,
        result_count=len(results),
        sources=[
            result.get("filename")
            for result in results
        ],
    )


def log_tool_call(order_id, success):
    """
    Log order-tool usage without logging private order data.
    """

    log_event(
        "order_lookup",
        order_id=order_id,
        success=success,
    )


def log_handoff(reason):
    log_event(
        "handoff",
        reason=reason,
    )


def log_agent_response():
    log_event(
        "agent_response",
    )