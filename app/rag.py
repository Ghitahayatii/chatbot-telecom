"""Le cœur du projet : le RAG (Retrieval-Augmented Generation).

Le principe en 3 étapes :
  1. INDEXATION  : on découpe les documents en petits morceaux (« chunks »)
                   et on transforme chaque morceau en vecteur de nombres (« embedding »).
  2. RECHERCHE   : quand une question arrive, on la transforme aussi en vecteur
                   et on cherche les morceaux les plus proches (similarité cosinus).
  3. GÉNÉRATION  : on envoie à l'IA la question + ces morceaux ; pour les questions
                   sur NovaTel, elle doit répondre UNIQUEMENT à partir de ces documents.
"""
import hashlib
import json
import logging
import os
from pathlib import Path

import numpy as np

log = logging.getLogger("chatbot")

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "data" / "documents"
# Sur Vercel (hébergement serverless), seul le dossier /tmp est modifiable
INDEX_FILE = Path("/tmp/index.json") if os.getenv("VERCEL") else ROOT / "data" / "index.json"

CHUNK_SIZE = 900  # nombre max de caractères par morceau

PROMPT = """Tu es l'assistant virtuel du service client de NovaTel, un opérateur télécom.
Réponds en français, de façon claire, polie et concise.

Règles :
1. Si la question concerne NovaTel (offres, prix, factures, procédures, pannes, roaming,
   carte SIM...), utilise UNIQUEMENT les informations des DOCUMENTS ci-dessous.
   N'invente jamais de prix, de délai ou de procédure NovaTel.
   Si l'information n'est pas dans les documents, dis que tu ne l'as pas, propose de
   contacter le service client au 777 (gratuit depuis une ligne NovaTel)
   et commence ta réponse par [HORS_SUJET].
2. Si c'est une question générale qui ne concerne pas NovaTel (culture générale,
   informatique, explication d'un terme technique, calcul...), réponds brièvement
   avec tes connaissances générales et commence ta réponse par [GENERAL].
3. Si c'est une simple salutation ou un remerciement, réponds poliment en une phrase
   et commence ta réponse par [SALUTATION].

DOCUMENTS :
{context}

QUESTION : {question}

RÉPONSE :"""


# ---------------------------------------------------------------- 1. Indexation
def load_documents(folder: Path = DOCS_DIR):
    docs = []
    for path in sorted(folder.glob("*")):
        if path.suffix.lower() in (".md", ".txt"):
            docs.append((path.name, path.read_text(encoding="utf-8")))
        elif path.suffix.lower() == ".pdf":
            from pypdf import PdfReader

            text = "\n\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
            docs.append((path.name, text))
    return docs


def chunk_text(text: str, size: int = CHUNK_SIZE):
    """Découpe par paragraphes, en regroupant les petits paragraphes ensemble."""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks, current, title = [], "", ""
    for para in paragraphs:
        if para.startswith("#"):
            title = para.lstrip("# ").strip()  # on garde le titre de la section
        if current and len(current) + len(para) > size:
            chunks.append(current)
            current = f"{title}\n{para}" if title and not para.startswith("#") else para
        else:
            current = f"{current}\n\n{para}" if current else para
    if current:
        chunks.append(current)
    return chunks


def docs_fingerprint(docs):
    """Empreinte des documents : si un document change, l'index est reconstruit."""
    h = hashlib.sha256()
    for name, text in docs:
        h.update(name.encode() + text.encode())
    return h.hexdigest()[:16]


def build_index(provider, docs=None):
    docs = docs if docs is not None else load_documents()
    if not docs:
        raise RuntimeError(f"Aucun document trouvé dans {DOCS_DIR}")
    chunks = [{"source": name, "text": c} for name, text in docs for c in chunk_text(text)]
    vectors = provider.embed([c["text"] for c in chunks], task="RETRIEVAL_DOCUMENT")
    index = {
        "provider": provider.name,
        "fingerprint": docs_fingerprint(docs),
        "chunks": chunks,
        "vectors": vectors,
    }
    try:
        INDEX_FILE.write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
    except OSError:  # disque en lecture seule : l'index reste simplement en mémoire
        log.warning("Impossible d'enregistrer l'index sur le disque : il reste en mémoire")
    log.info("Index créé : %d documents, %d morceaux", len(docs), len(chunks))
    return index


# ---------------------------------------------------------------- 2 + 3. Recherche et réponse
class RagEngine:
    def __init__(self, provider, rebuild: bool = False):
        self.provider = provider
        docs = load_documents()
        index = None
        if INDEX_FILE.exists() and not rebuild:
            index = json.loads(INDEX_FILE.read_text(encoding="utf-8"))
            if index.get("provider") != provider.name:
                log.info("Index créé avec un autre fournisseur : reconstruction")
                index = None
            elif index.get("fingerprint") != docs_fingerprint(docs):
                log.info("Les documents ont changé : reconstruction de l'index")
                index = None
        self.index = index or build_index(provider, docs)
        self.chunks = self.index["chunks"]
        self.matrix = np.array(self.index["vectors"], dtype=np.float32)

    def search(self, question: str, k: int = 4):
        q = np.array(self.provider.embed([question], task="RETRIEVAL_QUERY")[0], dtype=np.float32)
        scores = self.matrix @ q  # vecteurs normalisés : produit scalaire = similarité cosinus
        best = np.argsort(scores)[::-1][:k]
        return [
            {**self.chunks[i], "score": round(float(scores[i]), 3)}
            for i in best
            if scores[i] >= self.provider.min_score
        ]

    def answer(self, question: str):
        found = self.search(question)
        if not found and self.provider.name == "demo":
            return {
                "answer": "Je n'ai pas trouvé cette information dans la documentation NovaTel. "
                "Vous pouvez contacter le service client au 777 (gratuit depuis une ligne NovaTel).",
                "sources": [],
                "type": "inconnu",
            }
        context = "\n\n".join(
            f"[Source {i + 1} : {c['source']}]\n{c['text']}" for i, c in enumerate(found)
        ) or "(aucun document pertinent)"
        reply = self.provider.generate(PROMPT.format(context=context, question=question))

        # L'IA indique par un marqueur le type de sa réponse : on adapte l'affichage
        if "[SALUTATION]" in reply:
            return {"answer": _clean(reply), "sources": [], "type": "salutation"}
        if "[GENERAL]" in reply:
            note = "**Réponse générale (hors documentation NovaTel) :**\n\n"
            return {"answer": note + _clean(reply), "sources": [], "type": "general"}
        if "[HORS_SUJET]" in reply:
            return {"answer": _clean(reply), "sources": [], "type": "inconnu"}

        sources = []
        for c in found:
            if c["source"] not in [s["document"] for s in sources]:
                sources.append({"document": c["source"], "score": c["score"]})
        return {"answer": reply, "sources": sources, "type": "documents"}


def _clean(reply: str) -> str:
    """Retire les marqueurs techniques avant d'afficher la réponse."""
    for marker in ("[SALUTATION]", "[GENERAL]", "[HORS_SUJET]"):
        reply = reply.replace(marker, "")
    return reply.strip()