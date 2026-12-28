# Interview Coach

Local interview practice for a small Windows laptop. It asks questions from your CV and a job
description, records your answer on your mic, and gives feedback. Data stays on your computer.

It is for practice. It does not capture the other side of a call or feed answers during a real
interview.

## Run
1. Install Python (tick "Add to PATH" and "tcl/tk").
2. Double click `setup.bat` once.
3. Double click `run.bat`. Dashboard: http://127.0.0.1:8765
4. Close the windows to stop.

Keep the `local-ai` folder next to this one. See [TOOLS.md](TOOLS.md).

## Changed from the first starter
| Before | Now | Why |
|---|---|---|
| Ollama | llama.cpp | Much less disk |
| PySide6 | tkinter | Nothing extra to install |
| soundcard + scipy, 6 second chunks | Browser records one whole answer | Sentences aren't cut in half |
| Kept in memory | SQLite history | Sessions are saved |
| Whole CV cut at 5,000 characters | Picks the relevant parts | Better fit for small context |
| Any web page could call the API | Local origin only | Privacy |

## Also
- STAR scores, follow-up questions and screen recording of your practice.
- History is deleted after 30 days.
- To host it online with logins, see [deploy/README.md](deploy/README.md).
- Scanned CVs are not supported. Paste the text instead.

A 1.5B model gives rough feedback. Treat it as a prompt to think, not a verdict.

## Test
`pip install -r requirements.txt -r requirements-dev.txt` then `python -m pytest`
