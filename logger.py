"""Best-effort local SQLite logging for tutoring interactions."""

import logging
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

LOGGER = logging.getLogger(__name__)
DATABASE_PATH = Path(__file__).with_name("geography_tutor.sqlite3")


def _remove_common_personal_data(question: str) -> str:
    """Redact common direct identifiers before a question is written to disk."""
    question = re.sub(
        r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
        "[redacted email]",
        question,
        flags=re.IGNORECASE,
    )
    question = re.sub(
        r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)",
        "[redacted phone]",
        question,
    )
    question = re.sub(
        r"\b(my name is|i am|i'm)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?",
        r"\1 [redacted name]",
        question,
        flags=re.IGNORECASE,
    )
    return question


def log_interaction(
    question: str,
    matched_topic: str | None,
    prepared_answer: str,
    final_response: str,
) -> None:
    """Save an interaction locally; logging problems never interrupt learning."""
    try:
        connection = sqlite3.connect(DATABASE_PATH, timeout=3)
        try:
            with connection:
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS interactions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        question TEXT NOT NULL,
                        matched_topic TEXT,
                        prepared_answer TEXT NOT NULL,
                        final_response TEXT NOT NULL,
                        timestamp TEXT NOT NULL
                    )
                    """
                )
                connection.execute(
                    """
                    INSERT INTO interactions
                        (question, matched_topic, prepared_answer, final_response, timestamp)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        _remove_common_personal_data(question),
                        matched_topic,
                        prepared_answer,
                        final_response,
                        datetime.now(timezone.utc).isoformat(),
                    ),
                )
        finally:
            connection.close()
    except (sqlite3.Error, OSError) as error:
        LOGGER.warning("Could not save tutoring interaction to the local database: %s", error)
