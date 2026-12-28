"""Measures that don't need an AI model."""
import re

FILLERS = ("um", "umm", "uh", "erm", "you know", "basically", "actually", "sort of", "kind of")


def measure(answer: str, seconds: float = 0) -> dict:
    text = answer.lower()
    count = len(re.findall(r"[\w']+", text))
    fillers = {f: n for f in FILLERS if (n := len(re.findall(rf"\b{f}\b", text)))}
    return {
        "words": count,
        "seconds": round(seconds),
        "words_per_minute": round(count / seconds * 60) if seconds > 0 else None,
        "fillers": fillers,
        "has_number": bool(re.search(r"\d", text)),
    }
