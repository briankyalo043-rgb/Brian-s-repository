import threading
from pathlib import Path

from fastapi import Depends, FastAPI, File, HTTPException, Request, Response, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import config, delivery, documents, limits, llm, rubric, speech, store

COOKIE = "coach_session"
app = FastAPI(title="Interview Coach", docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(TrustedHostMiddleware,
                   allowed_hosts=[config.HOST] if config.HOSTED else ["127.0.0.1", "localhost"])
_states = {}  # one practice state per user
_lock = threading.Lock()


@app.middleware("http")
async def guard(request: Request, call_next):
    """Block other websites and oversized bodies; add security headers."""
    origin = request.headers.get("origin")
    expected = (f"https://{config.HOST}" if config.HOSTED
                else f"http://{request.headers.get('host')}")
    if origin and origin != expected:
        return JSONResponse({"detail": "Blocked"}, status_code=403)
    length = request.headers.get("content-length", "0")
    if not length.isdigit() or int(length) > config.MAX_UPLOAD + 100_000:
        return JSONResponse({"detail": "File too large"}, status_code=413)
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Cache-Control"] = "no-store"
    return response


def current_user(request: Request) -> str:
    if not config.HOSTED:
        return "local"
    token = request.cookies.get(COOKIE)
    name = store.user_for(token) if token else None
    if not name:
        raise HTTPException(401, "Please sign in")
    return name


def state_of(user: str) -> dict:
    with _lock:
        return _states.setdefault(
            user, {"cv": "", "job": "", "question": "", "feedback": "", "answer": "", "asked": []})


def limit(user: str, action: str, per_minute: int):
    if not limits.allow(f"{action}:{user}", per_minute):
        raise HTTPException(429, "Too many requests. Wait a minute.")


def model(prompt):
    try:
        return llm.ask(prompt, max_tokens=350)
    except llm.ModelUnavailable as e:
        raise HTTPException(503, str(e))


def read_upload(file: UploadFile) -> bytes:
    data = file.file.read(config.MAX_UPLOAD + 1)
    if len(data) > config.MAX_UPLOAD:
        raise HTTPException(413, "File too large")
    return data


class Login(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=200)


class Context(BaseModel):
    cv: str = Field("", max_length=documents.MAX_CHARS)
    job: str = Field("", max_length=documents.MAX_CHARS)


class Answer(BaseModel):
    answer: str = Field(min_length=1, max_length=8000)
    seconds: float = Field(0, ge=0, le=3600)


@app.get("/")
def page():
    return FileResponse(Path(__file__).with_name("index.html"))


@app.get("/health")
def health():
    return {"ok": True}


# plain "def" routes run in a thread, so slow work doesn't freeze the app
@app.post("/login")
def login(body: Login, request: Request, response: Response):
    limit(request.client.host if request.client else "?", "login-ip", 20)
    limit(body.name, "login-name", 5)
    token = store.login(body.name, body.password)
    if not token:
        raise HTTPException(401, "Wrong name or password")
    response.set_cookie(COOKIE, token, httponly=True, secure=config.HOSTED,
                        samesite="strict", max_age=config.SESSION_HOURS * 3600)
    return {"ok": True}


@app.post("/logout")
def logout(request: Request, response: Response, user: str = Depends(current_user)):
    token = request.cookies.get(COOKIE)
    if token:
        store.logout(token)
    with _lock:
        _states.pop(user, None)
    response.delete_cookie(COOKIE)
    return {"ok": True}


@app.get("/state")
def get_state(user: str = Depends(current_user)):
    s = state_of(user)
    return {"question": s["question"], "feedback": s["feedback"]}


@app.post("/context")
def context(c: Context, user: str = Depends(current_user)):
    state_of(user).update(cv=c.cv, job=c.job)
    return {"ok": True}


@app.post("/document")
def document(file: UploadFile = File(...), user: str = Depends(current_user)):
    limit(user, "document", 10)
    data = read_upload(file)
    try:
        return {"text": documents.extract_text(file.filename or "", data)}
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception:
        raise HTTPException(400, "Could not read that file")


@app.post("/question")
def question(user: str = Depends(current_user)):
    limit(user, "model", 10)
    s = state_of(user)
    cv = documents.relevant(s["cv"], s["job"])
    q = model(llm.question_prompt(cv, s["job"], s["asked"]))
    s.update(question=q, feedback="", answer="")
    s["asked"].append(q)
    del s["asked"][:-10]
    return {"question": q}


@app.post("/followup")
def followup(user: str = Depends(current_user)):
    limit(user, "model", 10)
    s = state_of(user)
    if not s["answer"]:
        raise HTTPException(400, "Get feedback on an answer first")
    q = model(llm.followup_prompt(s["question"], s["answer"]))
    s.update(question=q, feedback="", answer="")
    return {"question": q}


@app.post("/transcribe")
def transcribe(file: UploadFile = File(...), user: str = Depends(current_user)):
    limit(user, "transcribe", 6)
    data = read_upload(file)
    try:
        text, seconds = speech.transcribe(data)
    except speech.TooLong as e:
        raise HTTPException(413, str(e))
    except Exception:
        raise HTTPException(400, "Could not transcribe that recording")
    return {"text": text, "seconds": seconds}


@app.post("/feedback")
def feedback(a: Answer, user: str = Depends(current_user)):
    limit(user, "model", 10)
    s = state_of(user)
    asked = s["question"]
    if not asked:
        raise HTTPException(400, "Get a question first")
    cv = documents.relevant(s["cv"], asked)
    text = model(llm.feedback_prompt(asked, a.answer, cv, s["job"]))
    details = {"delivery": delivery.measure(a.answer, a.seconds), "scores": rubric.parse(text)}
    store.save(user, asked, a.answer, text, details)
    s.update(feedback=text, answer=a.answer)
    return {"feedback": text, **details}


@app.get("/history")
def history(user: str = Depends(current_user)):
    return store.history(user)


@app.delete("/history")
def clear_history(user: str = Depends(current_user)):
    store.clear(user)
    with _lock:
        _states.pop(user, None)
    return {"ok": True}
