# Chatbot IA NovaTel – RAG déployé sur Azure

Assistant virtuel de service client pour un opérateur télécom (fictif : **NovaTel**).
Il répond aux questions des clients **à partir des documents de l'entreprise** grâce à la technique **RAG** (Retrieval-Augmented Generation), avec l'IA **Google Gemini**.

![Architecture](docs/architecture.png)

## Technologies
- **IA** : Google Gemini (génération) + embeddings `gemini-embedding-001` (recherche sémantique)
- **Backend** : Python, FastAPI
- **Recherche** : index vectoriel (similarité cosinus avec NumPy)
- **Conteneur** : Docker
- **CI/CD** : GitHub Actions → GitHub Container Registry
- **Cloud** : Microsoft Azure Container Apps

## Démarrage rapide
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
uvicorn app.main:app --reload     # puis ouvrir http://localhost:8000
```
Sans clé API, l'application démarre en **mode démo**. Pour la vraie IA, créer un fichier `.env` (voir `.env.example`).

👉 **Le guide complet, pas à pas, est dans [GUIDE.md](GUIDE.md).**

![Capture](docs/capture-chatbot.png)
