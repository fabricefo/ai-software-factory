# 🏭 Agentic Software Factory Studio

> **Plateforme d'ingénierie logicielle multi-agents orchestrée par LangGraph.**  
> Modélisez, configurez, exécutez et supervisez des cycles de développement logiciel (SDLC) complets via un DSL déclaratif et un studio visuel low-code.

---

## 🎯 Vision

**Agentic Software Factory Studio** propose une expérience visuelle et déclarative (inspirée de LangGraph Studio et n8n) pour orchestrer des équipes d'agents IA spécialisés sur l'intégralité du cycle de vie logiciel :

- **Expérience Low-Code** : configuration complète des workflows, agents, compétences (*skills*) et outils (*MCP/tools*) sans modifier une seule ligne de code Python.
- **Compilateur Dynamique LangGraph** : traduction automatique du DSL JSON/YAML en graphe d'états exécutable (`StateGraph`), avec gestion d'état centralisé, routage conditionnel et points d'arrêt.
- **Rôles SDLC Spécialisés** : Product Owner, Architect, Tech Lead, Developer, Code Reviewer, QA, Security, DevOps, SRE.
- **Boucles de Rétroaction Intelligentes** : réinjection contextuelle et itérations de correction automatisées (Developer 🔁 Reviewer / QA / Security).
- **Standard SKILL.md** : format ouvert et interopérable avec métadonnées YAML, instructions Markdown, scripts et templates.
- **Gouvernance & Sécurité** : Human-in-the-loop (HITL) pour les actions sensibles, sandboxing Docker, contrôle des coûts et observabilité.

---

## 🏛 Architecture Globale

```text
┌─────────────────────────────────────────────────────────────────┐
│               Frontend — React / XYFlow Studio                  │
│   Palette Composants  │  Canvas Graphique  │  Inspecteur Nœud   │
└────────────────────────────────┬────────────────────────────────┘
                                 │ REST / SSE
┌────────────────────────────────▼────────────────────────────────┐
│               Backend — FastAPI & Moteur LangGraph              │
│  ┌───────────────────────┐          ┌────────────────────────┐  │
│  │   Catalog Registries  │          │   Workflow Compiler    │  │
│  │ (Agents, Skills, WFs) │─────────▶│    (JSON ➔ LangGraph)  │  │
│  └───────────────────────┘          └───────────┬────────────┘  │
│                                                 ▼               │
│                                     ┌────────────────────────┐  │
│                                     │     State Execution    │  │
│                                     │  (Checkpointer / HITL) │  │
│                                     └────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### Stack Technique

- **Backend** : Python 3.12, FastAPI, LangGraph, LangChain Core, Pydantic v2, Uvicorn, uv.
- **Frontend** : React 18/19, TypeScript, Vite, `@xyflow/react` (React Flow), Tailwind CSS, shadcn/ui.
- **Catalogues & Formats** : Spécifications JSON/YAML, format standardisé `SKILL.md`.

---

## 📂 Structure du Projet

```text
ai-software-factory/
├── backend/                  # Moteur d'orchestration & API FastAPI
│   ├── app/
│   │   ├── api/              # Endpoints REST (workflows, agents, skills, runs)
│   │   ├── engine/           # Compilateur LangGraph, exécuteur, état, prompts
│   │   ├── registries/       # Registres Agents, Skills (SKILL.md) et Workflows
│   │   ├── schemas/          # Modèles de données Pydantic v2
│   │   └── main.py           # Point d'entrée de l'application FastAPI
│   ├── tests/                # Tests unitaires et d'intégration (pytest-asyncio)
│   └── pyproject.toml        # Gestion des dépendances uv
├── catalogs/                 # Définitions déclaratives de référence
│   ├── agents/               # Profils JSON (Architect, Developer, DevOps, QA...)
│   ├── skills/               # Compétences au standard SKILL.md
│   └── workflows/            # Workflow SDLC complet (JSON / YAML)
├── docs/                     # Architecture, ADRs et métamodèle
│   ├── adrs/                 # Architecture Decision Records fondateurs (ADR 001 à 005)
│   └── architecture/         # Métamodèle formel des entités
├── DECISIONS.md              # Registre des décisions d'architecture
├── PROGRESS.md               # Journal de progression et jalons
├── PROJECT.md                # Cadrage détaillé et spécifications fonctionnelles
└── TASKS.md                  # Backlog priorisé par phases
```

---

## 🚀 Démarrage Rapide

### Option A — Avec Docker Compose (Recommandé)

Lancez l'ensemble de la plateforme (PostgreSQL, Backend FastAPI et Frontend Studio Nginx) en une seule commande :

```bash
# Copier le fichier d'exemple d'environnement
cp .env.example .env

# Lancer tous les services
docker compose up -d
```

- **Frontend Studio** : [http://localhost:5173](http://localhost:5173)
- **API Backend FastAPI & Documentation** : [http://localhost:8000/docs](http://localhost:8000/docs)
- **Base PostgreSQL** : `localhost:5432` (base `software_factory`)

Pour arrêter les services :
```bash
docker compose down
```

### Option B — En local sans Docker

#### Prérequis
- Python ≥ 3.12
- Node.js ≥ 20
- [uv](https://github.com/astral-sh/uv) (recommandé)

#### Backend FastAPI

```bash
cd backend

# Synchronisation de l'environnement virtuel avec uv
uv sync

# Exécution des tests unitaires
uv run pytest

# Lancement du serveur API (FastAPI)
uv run uvicorn app.main:app --reload --port 8000
```

#### Frontend Studio

```bash
cd frontend
npm install
npm run dev
```

---

## 🗺 Feuille de Route (Roadmap)

- [x] **Phase 1 — Socle (Fondations & Moteur)** : Métamodèle, ADRs, schemas Pydantic, parser `SKILL.md`, compilateur dynamique LangGraph, API FastAPI, catalogues de référence.
- [ ] **Phase 1 — Studio Visuel** : Interface React Flow 3 panneaux, glisser-déposer, inspection de nœud et export YAML.
- [ ] **Phase 2 — Runtime & Exécution Réelle** : Connecteurs LLM (OpenAI, Anthropic, Ollama), persistance PostgreSQL/pgvector, streaming SSE temps réel, Human-in-the-loop.
- [ ] **Phase 3 — Outils & Intégrations** : Intégration MCP (Model Context Protocol), sandbox Docker, connecteurs GitHub/GitLab, pipelines CI/CD.
- [ ] **Phase 4 — Industrialisation & Gouvernance** : RBAC d'entreprise, sous-graphes complexes, observabilité OpenTelemetry / LangSmith.

---

## 📚 Documentation Complète

- [Tutoriel : Utilisation & Intégration des Skills (TUTORIAL.md)](TUTORIAL.md)
- [Spécifications du Projet (PROJECT.md)](PROJECT.md)
- [Métamodèle d'Architecture (docs/architecture/metamodel.md)](docs/architecture/metamodel.md)
- [Architecture Decision Records (docs/adrs/)](docs/adrs/)
- [Backlog & Tâches (TASKS.md)](TASKS.md)

---

## 📄 Licence

Ce projet est sous licence MIT.
