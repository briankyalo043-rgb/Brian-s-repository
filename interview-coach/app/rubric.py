"""Read the STAR scores out of the model's reply."""
import re

PARTS = ("Situation", "Task", "Action", "Result")


def parse(reply: str) -> dict:
    """Return {part: 0..2}, or {} if the model didn't follow the format."""
    scores = {}
    for part in PARTS:
        m = re.search(rf"^\W*{part}\W*?\s*([0-2])\b", reply, re.M | re.I)
        if not m:
            return {}
        scores[part] = int(m.group(1))
    return scores
