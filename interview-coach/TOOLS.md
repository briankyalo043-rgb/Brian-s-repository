# Tools

## From this repo
| Tool | Where | Job |
|---|---|---|
| local-ai starter (llama.cpp + Qwen2.5) | `../local-ai` | Runs the language model. Required |

Checked but not needed: `ai-studio-stack` (VoiceStudio could transcribe, but it is a second heavy
server), `africa-support-desk`, `trading-desk`, `actuarial-toolkit`.

## From other projects
| Tool | Job | Needed |
|---|---|---|
| [Python 3.11+](https://www.python.org/downloads/) with "tcl/tk" ticked | Runs the app and panel | Yes |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | Model server, fetched by local-ai | Yes |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | Speech to text, includes Silero VAD | Yes |
| [FastAPI](https://github.com/fastapi/fastapi), [Uvicorn](https://github.com/encode/uvicorn) | Local web app | Yes |
| [pypdf](https://github.com/py-pdf/pypdf), [python-docx](https://github.com/python-openxml/python-docx) | Reads your CV | Yes |
| [pytest](https://github.com/pytest-dev/pytest) | Tests | Only for changing code |

## Keeping it running
- Keep at least 3 GB free before setup.
- Close Chrome tabs you don't need. 8 GB RAM is shared by everything.
- Start with `run.bat`. It opens the model, the panel and the dashboard.
- First question and first recording are slow because models download. After that it works offline.
