"""Talks to the local llama.cpp server started by local-ai/start.bat.
Any OpenAI-style local server works; set LLM_URL to change it."""
import os

import httpx

URL = os.getenv("LLM_URL", "http://127.0.0.1:8080/v1/chat/completions")
MODEL = os.getenv("LLM_MODEL", "local")

SYSTEM = ("You are an interview practice coach. Be brief and honest. "
          "Never invent jobs, qualifications, results or numbers for the candidate.")


class ModelUnavailable(Exception):
    pass


def ask(prompt: str, max_tokens: int = 300) -> str:
    try:
        r = httpx.post(URL, timeout=300, json={
            "model": MODEL,
            "temperature": 0.3,
            "max_tokens": max_tokens,
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": prompt}],
        })
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"].strip()
    except (httpx.HTTPError, KeyError, IndexError, ValueError) as e:
        raise ModelUnavailable("Local model not reachable. Run local-ai/start.bat first.") from e


def question_prompt(cv: str, job: str, asked: list) -> str:
    avoid = "\n".join(asked[-5:]) or "none"
    return (f"Job description:\n{job[:1500]}\n\nCandidate CV extract:\n{cv}\n\n"
            f"Already asked:\n{avoid}\n\n"
            "Ask ONE new interview question for this role. Reply with the question only.")


def feedback_prompt(question: str, answer: str, cv: str, job: str) -> str:
    return (f"Job description:\n{job[:1500]}\n\nCandidate CV extract:\n{cv}\n\n"
            f"Question: {question}\nCandidate's answer: {answer[:2500]}\n\n"
            "First score each part 0 (missing), 1 (weak) or 2 (clear), one per line, "
            "exactly like this:\nSituation: 1\nTask: 1\nAction: 1\nResult: 1\n"
            "Then give: one thing done well, the biggest gap, and how to fix it. "
            "Mark missing facts as [your example]. Say if you are unsure.")


def followup_prompt(question: str, answer: str) -> str:
    return (f"Interview question: {question}\nCandidate's answer: {answer[:2500]}\n\n"
            "Ask ONE follow-up question about the weakest or vaguest part. "
            "Reply with the question only.")
