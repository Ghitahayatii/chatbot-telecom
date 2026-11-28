"""Connexion au modèle d'IA.

Deux « fournisseurs » possibles :
  - GeminiProvider : la vraie IA de Google (il faut une clé GEMINI_API_KEY)
  - DemoProvider   : un mode démo SANS clé, pour tester l'application tout de suite
                     (il ne « réfléchit » pas, il renvoie juste l'extrait le plus proche)
"""
import hashlib
import logging
import math
import os
import re

log = logging.getLogger("chatbot")

EMBED_MODEL = os.getenv("EMBED_MODEL", "gemini-embedding-001")
EMBED_DIM = 768
# Modèle conseillé par Google en novembre 2026. Si ce nom n'existe plus,
# on essaie automatiquement le suivant (on peut aussi le choisir dans .env avec CHAT_MODEL=...).
FAST_MODELS = ["gemini-3.1-flash-lite", "gemini-3.5-flash-lite", "gemini-3.8-flash"]
CHAT_MODELS = [m for m in [os.getenv("CHAT_MODEL"), *FAST_MODELS] if m]
THINKING_LEVEL = os.getenv("THINKING_LEVEL", "low")


def _normalize(vec):
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


class GeminiProvider:
    name = "gemini"
    # En dessous de ce score de similarité, un morceau est considéré hors sujet.
    # À ajuster avec scripts/evaluate.py si besoin.
    min_score = float(os.getenv("MIN_SCORE", "0.45"))

    def __init__(self, api_key: str):
        from google import genai  # import ici pour que le mode démo marche sans la librairie
        from google.genai import types

        self._types = types
        # timeout de 60 s : on ne laisse jamais l'utilisateur attendre plus longtemps
        self.client = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=60_000))

    def embed(self, texts, task="RETRIEVAL_DOCUMENT"):
        from google.genai import types

        vectors = []
        for i in range(0, len(texts), 50):  # par paquets de 50 textes
            result = self.client.models.embed_content(
                model=EMBED_MODEL,
                contents=texts[i : i + 50],
                config=types.EmbedContentConfig(task_type=task, output_dimensionality=EMBED_DIM),
            )
            vectors += [_normalize(e.values) for e in result.embeddings]
        return vectors

    def generate(self, prompt: str) -> str:
        types = self._types
        # Les modèles Gemini 3 « réfléchissent » avant de répondre (niveau "high" par défaut),
        # ce qui peut prendre très longtemps. Pour un chatbot, "low" suffit et répond vite.
        try:
            fast = types.GenerateContentConfig(
                thinking_config=types.ThinkingConfig(thinking_level=THINKING_LEVEL)
            )
        except Exception:  # ancienne version de la librairie google-genai
            fast = None
        last_error = None
        for model in CHAT_MODELS:
            for config in ([fast, None] if fast else [None]):  # si le réglage est refusé, on réessaie sans
                try:
                    response = self.client.models.generate_content(
                        model=model, contents=prompt, config=config
                    )
                    return (response.text or "").strip()
                except Exception as exc:  # modèle introuvable, quota dépassé...
                    log.warning("Modèle %s indisponible : %s", model, exc)
                    last_error = exc
        raise RuntimeError(f"Aucun modèle Gemini disponible : {last_error}")


STOPWORDS = set(
    "les des une est que qui quoi quel quelle quels quelles pour par avec dans sur mon mes ton tes son ses "
    "notre votre vos nos leur leurs ces cet cette comment combien pourquoi quand faire fait peut peux "
    "pas plus moins tout tous toute toutes elle elles ils nous vous aux ont sont etre être avoir ai je "
    "suis mais donc car aussi bien très tres sans sous entre depuis".split()
)


class DemoProvider:
    """Mode démo : « embeddings » calculés à partir des mots (sans IA)."""

    name = "demo"
    min_score = 0.12

    @staticmethod
    def _words(text):
        words = re.findall(r"[a-zà-ÿ0-9]+", text.lower())
        return [w for w in words if len(w) > 2 and w not in STOPWORDS]

    def embed(self, texts, task="RETRIEVAL_DOCUMENT"):
        vectors = []
        for text in texts:
            vec = [0.0] * 256
            for word in self._words(text):
                stem = word[:6]  # « factures » et « facturation » se ressemblent
                h = int(hashlib.md5(stem.encode()).hexdigest(), 16)
                vec[h % 256] += 1.0
            vectors.append(_normalize(vec))
        return vectors

    def generate(self, prompt: str) -> str:
        context = prompt.split("DOCUMENTS :", 1)[-1].split("QUESTION :", 1)[0].strip()
        first = context.split("\n\n")[0] if context else ""
        first = re.sub(r"^\[Source \d+ : [^\]]+\]\s*", "", first)
        return (
            "(Mode démo, sans IA : ajoutez votre clé GEMINI_API_KEY pour de vraies réponses.)\n\n"
            "Voici le passage le plus pertinent trouvé dans la documentation :\n\n" + first[:700]
        )


def get_provider():
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if key:
        log.info("Fournisseur d'IA : Gemini")
        return GeminiProvider(key)
    log.warning("Pas de clé GEMINI_API_KEY : l'application démarre en MODE DÉMO")
    return DemoProvider()