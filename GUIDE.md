# Guide pas à pas (Windows) – Chatbot IA NovaTel

Ce guide part de zéro. Fais **une étape à la fois** et ne passe à la suivante que lorsque tu vois le résultat indiqué par « ✅ Tu dois voir ».
Si une étape ne marche pas : fais une capture d'écran de l'erreur et envoie-la à Claude.

| Étape | Ce que tu fais | Durée |
|---|---|---|
| 1 | Installer les outils | 20 min |
| 2 | Ouvrir le projet | 5 min |
| 3 | Lancer le chatbot sur ton PC (mode démo) | 10 min |
| 4 | Brancher la vraie IA (clé Gemini) | 10 min |
| 5 | Tester et mesurer (pour le rapport) | 10 min |
| 6 | Mettre le projet sur GitHub | 20 min |
| 7 | Mettre le chatbot en ligne sur Azure | 30 min |
| 8 | Bonus : déploiement automatique | 20 min |

---

## Comprendre le projet en 30 secondes

Un client pose une question (« Combien coûte le pass Europe ? »).
1. Le programme **cherche** dans les documents de NovaTel les passages qui parlent de ce sujet.
2. Il **envoie** la question + ces passages à l'IA Gemini, en lui disant : « réponds seulement avec ces informations ».
3. L'IA **rédige** une réponse claire, et on affiche les documents utilisés comme sources.

C'est ce qu'on appelle un **RAG** (*Retrieval-Augmented Generation* : génération augmentée par la recherche). L'avantage : l'IA n'invente pas, elle s'appuie sur les vrais documents de l'entreprise.

### Qui fait quoi dans le code ?

| Fichier | Rôle |
|---|---|
| `data/documents/` | Les documents FAQ de NovaTel (opérateur fictif) |
| `app/rag.py` | Le cœur : découpage des documents, recherche, construction de la question pour l'IA |
| `app/llm.py` | La connexion à Gemini (+ un mode démo sans IA) |
| `app/main.py` | Le serveur web (FastAPI) |
| `app/static/index.html` | La page de chat |
| `tests/` | Les tests automatiques |
| `Dockerfile` | La « recette » pour mettre l'application dans un conteneur |
| `.github/workflows/ci-cd.yml` | Le pipeline automatique GitHub Actions |

---

## Étape 1 – Installer les outils (une seule fois)

### 1.1 Python
1. Va sur https://www.python.org/downloads/ et clique sur le gros bouton jaune **Download Python 3.12** (ou 3.13).
2. Lance l'installateur. ⚠️ **TRÈS IMPORTANT : coche la case « Add python.exe to PATH »** en bas de la première fenêtre.
3. Clique sur **Install Now**.

### 1.2 Git
1. Va sur https://git-scm.com/download/win et télécharge la version **64-bit**.
2. Installe en laissant toutes les options par défaut (clique « Next » partout).

### 1.3 Visual Studio Code (l'éditeur de code)
1. Va sur https://code.visualstudio.com/ et installe-le.
2. Ouvre VS Code, clique sur l'icône des extensions (4 carrés à gauche), cherche **Python** et installe l'extension de Microsoft.

### 1.4 Vérification
Ouvre le menu Démarrer, tape **PowerShell**, ouvre-le et tape (puis Entrée après chaque ligne) :
```powershell
python --version
git --version
```
✅ **Tu dois voir** quelque chose comme `Python 3.12.x` et `git version 2.x`.
❌ Si `python` n'est pas reconnu : réinstalle Python en cochant bien « Add python.exe to PATH », puis ferme et rouvre PowerShell.

---

## Étape 2 – Ouvrir le projet

1. Fais un clic droit sur `chatbot-telecom.zip` → **Extraire tout…** → choisis le dossier `Documents`.
2. Ouvre VS Code → menu **File → Open Folder…** → sélectionne `Documents\chatbot-telecom\chatbot-telecom` (le dossier qui contient `GUIDE.md`).
3. Si VS Code demande « Do you trust the authors? » → **Yes, I trust**.
4. Ouvre un terminal dans VS Code : menu **Terminal → New Terminal**. Il s'ouvre en bas de l'écran.

✅ **Tu dois voir** dans le terminal une ligne qui se termine par `\chatbot-telecom>`.

> Toutes les commandes suivantes se tapent **dans ce terminal**.

---

## Étape 3 – Lancer le chatbot sur ton PC (mode démo)

### 3.1 Créer un « environnement virtuel » (une boîte isolée pour les librairies du projet)
```powershell
python -m venv .venv
```
puis l'activer :
```powershell
.venv\Scripts\Activate.ps1
```
✅ **Tu dois voir** `(.venv)` au début de la ligne du terminal.

❌ Si tu as une erreur rouge qui parle de « execution of scripts is disabled » / « l'exécution de scripts est désactivée », tape ceci une seule fois, puis réessaie la commande d'activation :
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```
(réponds `O` ou `Y` si on te pose une question)

### 3.2 Installer les librairies
```powershell
pip install -r requirements-dev.txt
```
Ça prend 1 à 3 minutes. ✅ **Tu dois voir** à la fin `Successfully installed ...`.

### 3.3 Démarrer le chatbot
```powershell
uvicorn app.main:app --reload
```
✅ **Tu dois voir** `Uvicorn running on http://127.0.0.1:8000` et un message `MODE DÉMO` (c'est normal, on n'a pas encore la clé).

Ouvre ton navigateur sur **http://localhost:8000** : la page « Assistant NovaTel » s'affiche avec un badge orange « Mode démo ». Clique sur une question suggérée.

📸 *Capture pour le rapport.*

Pour **arrêter** le chatbot : clique dans le terminal et appuie sur **Ctrl + C**.

---

## Étape 4 – Brancher la vraie IA (clé Gemini gratuite)

### 4.1 Créer la clé
1. Va sur https://aistudio.google.com/ et connecte-toi avec un compte Google.
2. Clique sur **Get API key** (ou « Obtenir une clé API ») → **Create API key**.
3. Copie la clé (elle commence souvent par `AIza...`).

⚠️ Cette clé est **secrète** : ne la mets jamais dans le code, ni sur GitHub, ni dans le rapport.

### 4.2 La donner au projet
1. Dans VS Code, à gauche, fais un clic droit sur le fichier `.env.example` → **Copy**, puis clic droit dans la liste → **Paste**.
2. Renomme la copie en **`.env`** (exactement, avec le point devant).
3. Ouvre `.env` et colle ta clé après le `=`, sans espace :
   ```
   GEMINI_API_KEY=AIzaSyXXXXXXXXXXXXXXXXXXXX
   ```
4. Enregistre (**Ctrl + S**).

### 4.3 Relancer
Dans le terminal : **Ctrl + C** puis à nouveau :
```powershell
uvicorn app.main:app --reload
```
Au premier démarrage, le programme « lit » les documents avec Gemini (quelques secondes).
✅ **Tu dois voir** dans le navigateur (actualise la page) le badge **« IA : Gemini · 6 documents »**. Pose une question : la réponse est maintenant rédigée par l'IA.

Essaie aussi une question hors sujet (« Donne-moi une recette de couscous ») : le chatbot doit répondre qu'il n'a pas l'information. C'est voulu, et c'est un bon point à montrer au jury.

📸 *Captures pour le rapport : une bonne réponse avec ses sources, et la question hors sujet.*

---

## Étape 5 – Tester et mesurer (résultats pour le rapport)

Ouvre un **deuxième terminal** (icône **+** en haut à droite du terminal), active l'environnement (`.venv\Scripts\Activate.ps1`), puis :

```powershell
pytest -v
```
✅ **Tu dois voir** `9 passed`.

```powershell
python scripts/evaluate.py
```
Ce script pose 12 questions dont on connaît la réponse et vérifie si le bon document est trouvé.
📝 **Note le résultat** (par ex. « 12/12 (100 %) » et le temps moyen) : il ira dans le rapport.
Pour comparer : en mode démo (recherche par mots-clés, sans IA), le score est de **10/12 (83 %)**.

---

## Étape 6 – Mettre le projet sur GitHub

### 6.1 Créer le dépôt
1. Crée un compte sur https://github.com (si tu n'en as pas).
2. Clique sur **+** (en haut à droite) → **New repository**.
3. Nom : `chatbot-telecom` · **Public** · ne coche rien d'autre → **Create repository**.

### 6.2 Envoyer le code
Dans le terminal de VS Code (remplace `TON-PSEUDO` par ton nom d'utilisateur GitHub) :
```powershell
git config --global user.name "Ghita Elasnaoui"
git config --global user.email "ton-email@exemple.com"
git init
git add .
git commit -m "Premier commit : chatbot RAG NovaTel"
git branch -M main
git remote add origin https://github.com/TON-PSEUDO/chatbot-telecom.git
git push -u origin main
```
Une fenêtre te demandera de te connecter à GitHub : accepte.

✅ **Tu dois voir** tes fichiers sur la page GitHub du dépôt. Vérifie que le fichier **`.env` n'y est PAS** (il est protégé par `.gitignore`).

### 6.3 Regarder le pipeline automatique
Sur GitHub, clique sur l'onglet **Actions**. Un pipeline « CI/CD Chatbot » s'est lancé tout seul :
1. **tests** : vérifie le code et lance les tests ;
2. **docker** : fabrique l'image Docker et la publie ;
3. **deploy** : ignoré pour l'instant (c'est le bonus de l'étape 8).

✅ **Tu dois voir** des coches vertes au bout de 2 à 3 minutes.

### 6.4 Rendre l'image publique (nécessaire pour Azure)
1. Sur la page d'accueil de ton profil GitHub → onglet **Packages** → clique sur `chatbot-telecom`.
2. **Package settings** (en bas à droite) → **Change visibility** → **Public** → confirme.

📸 *Capture pour le rapport : le pipeline vert.*

---

## Étape 7 – Mettre le chatbot en ligne sur Azure

### 7.1 Activer Azure for Students
1. Va sur https://azure.microsoft.com/free/students
2. Clique sur **Start free** / **Activer** et connecte-toi avec **l'e-mail de ton école**.
3. Suis la vérification (pas de carte bancaire demandée).

### 7.2 Créer l'application (Container App)
1. Va sur https://portal.azure.com
2. Dans la barre de recherche en haut, tape **Container Apps** → **+ Create** (ou **Créer**).
3. Onglet **Basics** :
   - Subscription : **Azure for Students**
   - Resource group : **Create new** → `rg-chatbot`
   - Container app name : `chatbot-novatel`
   - Region : **France Central** (si refusé, essaie **West Europe** ou **Sweden Central**)
   - Container Apps environment : laisse celui proposé (création automatique)
4. Onglet **Container** :
   - **Décoche** « Use quickstart image »
   - Image source : **Docker Hub or other registries**
   - Image type : **Public**
   - Registry login server : `ghcr.io`
   - Image and tag : `ton-pseudo/chatbot-telecom:latest` (pseudo **en minuscules**)
   - CPU and Memory : **0.5 CPU, 1 Gi**
5. Onglet **Ingress** :
   - Ingress : **Enabled**
   - Ingress traffic : **Accepting traffic from anywhere**
   - Target port : `8000`
6. **Review + create** → **Create**. Attends 2 à 5 minutes que le déploiement se termine → **Go to resource**.

### 7.3 Ajouter la clé Gemini de façon sécurisée
1. Dans ton application, menu de gauche : **Settings → Secrets** → **+ Add**
   - Key : `gemini-key` · Value : ta clé Gemini → **Add**.
2. Menu de gauche : **Application → Containers** → **Edit and deploy** → clique sur le conteneur → onglet **Environment variables** → **+ Add** :
   - Name : `GEMINI_API_KEY` · Source : **Reference a secret** · Value : `gemini-key`
3. **Save** → **Create** (une nouvelle « révision » se déploie).

> Les noms des menus Azure peuvent varier légèrement : si tu ne trouves pas un bouton, fais une capture et demande à Claude.

### 7.4 Tester
Dans **Overview**, copie l'**Application Url** (du type `https://chatbot-novatel.xxx.francecentral.azurecontainerapps.io`) et ouvre-la.
✅ **Tu dois voir** ton chatbot, en ligne, avec le badge « IA : Gemini ». Tu peux l'ouvrir depuis ton téléphone !

📸 *Captures pour le rapport : la page Overview d'Azure et le chatbot ouvert depuis l'URL publique.*

💡 Pour économiser les crédits : dans **Application → Scale**, mets *Min replicas* à **0**. L'application s'éteint quand personne ne l'utilise et se rallume à la première visite (quelques secondes d'attente).

---

## Étape 8 (bonus) – Déploiement automatique

Objectif : à chaque `git push`, la nouvelle version part toute seule sur Azure.

1. Sur le portail Azure, clique sur l'icône **Cloud Shell** `>_` en haut → choisis **Bash**.
2. Tape (remplace l'ID par celui affiché par la première commande) :
   ```bash
   az account show --query id -o tsv
   az ad sp create-for-rbac --name github-chatbot --role contributor \
     --scopes /subscriptions/TON-ID-DE-SOUSCRIPTION/resourceGroups/rg-chatbot --json-auth
   ```
3. Copie **tout** le bloc JSON affiché (de `{` à `}`).
4. Sur GitHub : ton dépôt → **Settings → Secrets and variables → Actions → New repository secret**
   - Name : `AZURE_CREDENTIALS` · Secret : colle le JSON → **Add secret**.
5. Fais une petite modification (par ex. le message d'accueil dans `app/static/index.html`), puis :
   ```powershell
   git add .
   git commit -m "Nouveau message d'accueil"
   git push
   ```
✅ **Tu dois voir** dans **Actions** l'étape **deploy** en vert, puis la modification en ligne après 2 à 3 minutes.

❌ Si la commande `az ad sp create-for-rbac` est refusée (certaines écoles bloquent cette autorisation), ce n'est pas grave : saute cette étape et explique-le dans le rapport comme une limite.

---

## Ajouter tes propres documents

Dépose des fichiers `.md`, `.txt` ou `.pdf` dans `data/documents/`, puis relance le chatbot : l'index est reconstruit automatiquement.

## Problèmes fréquents

| Problème | Solution |
|---|---|
| `python` n'est pas reconnu | Réinstaller Python en cochant « Add python.exe to PATH », puis rouvrir le terminal |
| Erreur « execution of scripts is disabled » | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `(.venv)` n'apparaît pas | Relancer `.venv\Scripts\Activate.ps1` (à faire à chaque nouveau terminal) |
| `uvicorn` n'est pas reconnu | L'environnement n'est pas activé (voir ligne précédente) |
| Le badge reste « Mode démo » | Le fichier s'appelle-t-il bien `.env` (et pas `.env.txt`) ? La clé est-elle collée sans espace ? Relancer uvicorn |
| Erreur 503 / « service IA indisponible » | Quota gratuit Gemini dépassé : attendre quelques minutes, ou vérifier la clé |
| Le chatbot répond « je n'ai pas l'information » alors que c'est dans les documents | Baisser le seuil : ajouter `MIN_SCORE=0.35` dans `.env` |
| Pipeline GitHub rouge à l'étape tests | Cliquer dessus, lire l'erreur et l'envoyer à Claude |
| Azure : « RequestDisallowedByPolicy » / région refusée | Choisir une autre région (West Europe, Sweden Central…) |
| Azure : l'application ne démarre pas | Vérifier que l'image GHCR est **publique** et que le nom est en minuscules ; voir **Monitoring → Log stream** |
