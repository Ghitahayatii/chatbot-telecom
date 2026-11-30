# Chatbot IA NovaTel – RAG déployé sur le cloud (Vercel)

Assistant virtuel de service client pour un opérateur télécom (fictif : **NovaTel**).
Il répond aux questions des clients **à partir des documents de l'entreprise** grâce à la technique **RAG** (Retrieval-Augmented Generation), avec l'IA **Google Gemini**.

🌐 **Application en ligne : [chatbot-telecom.vercel.app](https://chatbot-telecom.vercel.app)**

![Architecture](docs/architecture.png)

## Technologies
- **IA** : Google Gemini (`gemini-3.1-flash-lite`) + embeddings `gemini-embedding-001` (recherche sémantique)
- **Backend** : Python, FastAPI
- **Recherche** : index vectoriel (similarité cosinus avec NumPy)
- **Conteneur** : Docker (image publiée sur GitHub Container Registry)
- **CI/CD** : GitHub Actions (vérification du code, tests, construction de l'image Docker)
- **Cloud** : Vercel (serverless, offre Hobby gratuite), redéploiement automatique à chaque `git push`

## Démarrage rapide
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
uvicorn app.main:app --reload     # puis ouvrir http://localhost:8000
```
Sans clé API, l'application démarre en **mode démo**. Pour la vraie IA, créer un fichier `.env` (voir `.env.example`).
En ligne, la clé est stockée dans les variables d'environnement de Vercel (jamais dans le code).

👉 **Le guide complet, pas à pas, est dans [GUIDE.md](GUIDE.md).**

![Capture](docs/capture-chatbot.png)

---
Projet réalisé par **Ghita Elasnaoui** – ISMAGI, 2e année Cycle d'ingénieur en informatique (2026-2027), encadré par **M. Oussama HAMAL**.
