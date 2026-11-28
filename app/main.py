"""Application web du chatbot (FastAPI).

Pages et routes :
  /             -> l'interface de chat
  /api/chat     -> reçoit une question, renvoie la réponse + les sources
  /api/health   -> « je suis vivant » (utilisé par Azure pour surveiller l'app)
  /api/info     -> informations (mode, nombre de documents...)
  /docs         -> documentation automatique de l'API (Swagger)
"""
import logging
import time
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

load_dotenv()  # lit le fichier .env (clé API) s'il existe

from .llm import get_provider  # noqa: E402
from .rag import RagEngine  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("chatbot")
STATIC = Path(__file__).parent / "static"
state = {}


@asynccontextmanager
async def lifespan(_: FastAPI):
    state["engine"] = RagEngine(get_provider())
    yield


app = FastAPI(title="Chatbot NovaTel", version="1.0.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=STATIC), name="static")


class Question(BaseModel):
    question: str = Field(min_length=2, max_length=1000)


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC / "index.html")


@app.post("/api/chat")
def chat(q: Question):
    start = time.perf_counter()
    try:
        result = state["engine"].answer(q.question)
    except Exception as exc:
        log.exception("Erreur pendant la génération")
        raise HTTPException(status_code=503, detail="Le service IA est momentanément indisponible.") from exc
    result["duree_ms"] = round((time.perf_counter() - start) * 1000)
    log.info("Question traitée en %d ms", result["duree_ms"])
    return result


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/info")
def info():
    engine = state["engine"]
    return {
        "mode": engine.provider.name,
        "morceaux_indexes": len(engine.chunks),
        "documents": sorted({c["source"] for c in engine.chunks}),
    }
