# app/question_detection.py
import re
import time

QUESTION_STARTERS = (
    "what", "why", "when", "where", "who", "whom",
    "whose", "which", "how", "can you", "could you",
    "would you", "will you", "have you", "do you",
    "did you", "are you", "is there", "tell me",
    "describe", "explain", "walk me through"
)


def looks_like_question(text: str) -> bool:
    text = re.sub(r"\s+", " ", text.strip().lower())

    if len(text.split()) < 4:
        return False

    if "?" in text:
        return True

    return text.startswith(QUESTION_STARTERS)


class QuestionGate:
    """Avoids generating duplicate answers for repeated audio chunks."""

    def __init__(self, cooldown_seconds=8):
        self.last_text = ""
        self.last_time = 0
        self.cooldown = cooldown_seconds

    def accept(self, text: str) -> bool:
        now = time.monotonic()
        normalized = re.sub(r"\W+", " ", text.lower()).strip()

        if not normalized or not looks_like_question(text):
            return False

        if normalized == self.last_text:
            return False

        if now - self.last_time < self.cooldown:
            return False

        self.last_text = normalized
        self.last_time = now
        return True
