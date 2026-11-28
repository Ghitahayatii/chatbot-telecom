"""Diagnostic : mesure le temps de réponse de Gemini, modèle par modèle."""
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"], http_options=types.HttpOptions(timeout=30_000)
)
print("Version google-genai :", genai.__version__)

print("\nModèles 'flash' disponibles avec ta clé :")
try:
    names = [m.name.replace("models/", "") for m in client.models.list() if "flash" in m.name]
    print("  " + ", ".join(names))
except Exception as exc:
    print("  impossible de lister :", str(exc)[:150])

print("\nTest de rapidité (30 s maximum par essai) :")
for model in ["gemini-3.8-flash", "gemini-flash-latest", "gemini-3.1-flash-lite"]:
    for level in ["low", None]:
        cfg = (
            types.GenerateContentConfig(thinking_config=types.ThinkingConfig(thinking_level=level))
            if level
            else None
        )
        start = time.time()
        try:
            r = client.models.generate_content(model=model, contents="Réponds juste : bonjour", config=cfg)
            print(f"OK  {model:24} réflexion={level or 'défaut':7} {time.time() - start:5.1f} s")
        except Exception as exc:
            msg = str(exc).replace("\n", " ")[:120]
            print(f"ERR {model:24} réflexion={level or 'défaut':7} {time.time() - start:5.1f} s  {msg}")