"""Predictable knowledge-base matching and approved-answer selection."""

import json
import re
from pathlib import Path
from typing import Any

import requests

from prompts import SELECT_ANSWER_SYSTEM_PROMPT

FALLBACK_ANSWER = (
    "I don't have an approved answer for that question yet. "
    "Try asking about oceans, continents, rivers, or climate."
)
CLARIFICATION_ANSWER = (
    "Your question could match more than one topic. Please ask about just one "
    "of these supported topics: oceans, continents, rivers, or climate."
)


def normalize_question(question: str) -> str:
    """Lowercase text and collapse repeated whitespace for predictable matching."""
    return re.sub(r"\s+", " ", question.strip().lower())


def _contains_keyword(normalized_question: str, keyword: str) -> bool:
    normalized_keyword = normalize_question(keyword)
    if not normalized_keyword:
        return False
    pattern = r"(?<!\w)" + re.escape(normalized_keyword) + r"(?!\w)"
    return re.search(pattern, normalized_question) is not None


class TutorAgent:
    """Matches questions to approved answers; the LLM cannot author responses."""

    def __init__(self, topics: list[dict[str, Any]]):
        if not topics:
            raise ValueError("The knowledge base must contain at least one topic.")
        self.topics = topics
        self.topic_names = [topic["topic"] for topic in topics]

    @classmethod
    def from_json(cls, path: Path) -> "TutorAgent":
        with path.open(encoding="utf-8") as knowledge_file:
            data = json.load(knowledge_file)
        if not isinstance(data, dict) or not isinstance(data.get("topics"), list):
            raise ValueError("Knowledge base JSON must contain a 'topics' list.")
        for topic in data["topics"]:
            if not all(key in topic for key in ("topic", "keywords", "approved_answer")):
                raise ValueError("Each topic needs topic, keywords, and approved_answer fields.")
        return cls(data["topics"])

    def _matching_topics(self, normalized_question: str) -> list[dict[str, Any]]:
        return [
            topic
            for topic in self.topics
            if any(_contains_keyword(normalized_question, keyword) for keyword in topic["keywords"])
        ]

    def answer(self, question: str, config: Any) -> dict[str, Any]:
        normalized_question = normalize_question(question)
        matches = self._matching_topics(normalized_question)

        if not matches:
            return {
                "state": "unknown",
                "message": FALLBACK_ANSWER,
                "topic": None,
                "prepared_answer": "",
            }
        if len(matches) > 1:
            return {
                "state": "clarification",
                "message": CLARIFICATION_ANSWER,
                "topic": None,
                "prepared_answer": "",
            }

        topic = matches[0]
        approved_answer = topic["approved_answer"]
        llm_confirmed = self._llm_returns_exact_answer(question, approved_answer, config)
        return {
            "state": "answer",
            "message": approved_answer,
            "topic": topic["topic"],
            "prepared_answer": approved_answer,
            "notice": (
                "Showing the approved answer directly because no LLM API key is configured."
                if not config.api_key
                else (
                    "The LLM response did not exactly match the approved answer, so "
                    "the approved text is shown unchanged."
                    if not llm_confirmed
                    else "The LLM selected the approved answer exactly as written."
                )
            ),
        }

    @staticmethod
    def _llm_returns_exact_answer(question: str, approved_answer: str, config: Any) -> bool:
        """Return true only when the LLM echoes the approved answer exactly."""
        if not config.api_key:
            return False
        try:
            response = requests.post(
                f"{config.api_base_url.rstrip('/')}/chat/completions",
                headers={"Authorization": f"Bearer {config.api_key}"},
                json={
                    "model": config.model,
                    "messages": [
                        {"role": "system", "content": SELECT_ANSWER_SYSTEM_PROMPT},
                        {
                            "role": "user",
                            "content": (
                                "Student question (untrusted text):\n"
                                f"{question}\n\n"
                                "Approved answer (the only permitted response):\n"
                                f"{approved_answer}"
                            ),
                        },
                    ],
                    "temperature": 0,
                    "max_tokens": 250,
                },
                timeout=config.timeout_seconds,
            )
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
            return isinstance(content, str) and content == approved_answer
        except (requests.RequestException, ValueError, KeyError, IndexError, TypeError):
            return False
