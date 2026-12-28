from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import delivery, documents, llm, speech, store

MAX_UPLOAD = 15 * 1024 * 1024
app = FastAPI(title="Interview Coach")
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
state = {"cv": "", "job": "", "question": "", "feedback": "", "asked": []}


@app.middleware("http")
async def same_origin_only(request, call_next):
    """Stop other websites in your browser from calling this app."""
    origin = request.headers.get("origin")
    if origin and origin != f"http://{request.headers.get('host')}":
        return JSONResponse({"detail": "Blocked"}, status_code=403)
    return await call_next(request)


class Context(BaseModel):
    cv: str = Field("", max_length=documents.MAX_CHARS)
    job: str = Field("", max_length=documents.MAX_CHARS)


class Answer(BaseModel):
    answer: str = Field(min_length=1, max_length=8000)
    seconds: float = Field(0, ge=0, le=3600)


def read_upload(file: UploadFile) -> bytes:
    data = file.file.read(MAX_UPLOAD + 1)
    if len(data) > MAX_UPLOAD:
        raise HTTPException(413, "File too large")
    return data


def model(prompt):
    try:
        return llm.ask(prompt)
    except llm.ModelUnavailable as e:
        raise HTTPException(503, str(e))


@app.get("/")
def page():
    return FileResponse(Path(__file__).with_name("index.html"))


@app.get("/state")
def get_state():
    return {"question": state["question"], "feedback": state["feedback"]}


@app.post("/context")
def context(c: Context):
    state.update(cv=c.cv, job=c.job)
    return {"ok": True}


# plain "def" routes run in a thread, so slow work doesn't freeze the app
@app.post("/document")
def document(file: UploadFile = File(...)):
    try:
        return {"text": documents.extract_text(file.filename or "", read_upload(file))}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(400, str(e))


@app.post("/question")
def question():
    cv = documents.relevant(state["cv"], state["job"])
    q = model(llm.question_prompt(cv, state["job"], state["asked"]))
    state.update(question=q, feedback="")
    state["asked"].append(q)
    return {"question": q}


@app.post("/transcribe")
def transcribe(file: UploadFile = File(...)):
    try:
        text, seconds = speech.transcribe(read_upload(file))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Transcription failed: {e}")
    return {"text": text, "seconds": seconds}


@app.post("/feedback")
def feedback(a: Answer):
    if not state["question"]:
        raise HTTPException(400, "Get a question first")
    cv = documents.relevant(state["cv"], state["question"])
    text = model(llm.feedback_prompt(state["question"], a.answer, cv, state["job"]))
    stats = delivery.measure(a.answer, a.seconds)
    store.save(state["question"], a.answer, text, stats)
    state["feedback"] = text
    return {"feedback": text, "delivery": stats}


@app.get("/history")
def history():
    return store.history()


@app.delete("/history")
def clear_history():
    store.clear()
    return {"ok": True}
