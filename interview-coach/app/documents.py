"""Read a CV or job description and pick the parts that matter for a question."""
import io
import re

from docx import Document
from pypdf import PdfReader

MAX_CHARS = 20000
STOP = {"the", "and", "you", "your", "for", "with", "that", "this", "have", "was", "are",
        "about", "tell", "time", "when", "what", "how", "why", "did", "describe", "would"}


def extract_text(name: str, data: bytes) -> str:
    suffix = name.lower().rsplit(".", 1)[-1]
    if suffix == "pdf":
        text = "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages)
    elif suffix == "docx":
        doc = Document(io.BytesIO(data))
        lines = [p.text for p in doc.paragraphs]
        # many CVs keep their content in tables
        lines += [c.text for t in doc.tables for row in t.rows for c in row.cells]
        text = "\n".join(lines)
    elif suffix == "txt":
        text = data.decode("utf-8", errors="replace")
    else:
        raise ValueError("Use a PDF, DOCX or TXT file")
    if not text.strip():
        raise ValueError("No text found. A scanned PDF needs OCR first.")
    return text[:MAX_CHARS]


def words(text: str) -> set:
    return {w for w in re.findall(r"[a-z]{3,}", text.lower()) if w not in STOP}


def relevant(text: str, question: str, limit: int = 1800) -> str:
    """Return the blocks of text sharing the most words with the question."""
    blocks, current = [], ""
    for line in text.splitlines():
        if current and len(current) + len(line) > 400:
            blocks.append(current)
            current = ""
        current += line[:400] + "\n"
    if current.strip():
        blocks.append(current)
    wanted = words(question)
    ranked = sorted(range(len(blocks)), key=lambda i: (-len(wanted & words(blocks[i])), i))
    chosen, size = [], 0
    for i in ranked:
        if size + len(blocks[i]) <= limit:
            chosen.append(i)
            size += len(blocks[i])
    return "".join(blocks[i] for i in sorted(chosen)).strip()
