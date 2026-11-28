"""Reconstruit l'index des documents (à lancer après avoir ajouté des documents).

Usage :  python scripts/rebuild_index.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv  # noqa: E402

load_dotenv()
from app.llm import get_provider  # noqa: E402
from app.rag import RagEngine  # noqa: E402

engine = RagEngine(get_provider(), rebuild=True)
print(f"OK : {len(engine.chunks)} morceaux indexés (mode : {engine.provider.name})")
