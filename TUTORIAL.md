# Tutoriel : Utilisation et Intégration des Skills dans AI Software Factory

Ce guide présente les deux modes d'exécution des compétences (*skills*) dans **AI Software Factory** :
1. **Mode 1 — Autonome (Software Factory Seul)** : Utilisation des compétences de base embarquées dans ce dépôt.
2. **Mode 2 — Intégration Dynamique (`ai-sdlc-skills`)** : Cloner et monter directement le référentiel de compétences SDLC gouvernées [ai-sdlc-skills](https://github.com/fabricefo/ai-sdlc-skills).

---

## 1. Principes & Métamodèle

- **`ai-sdlc-skills`** : Bibliothèque méthodologique contenant les spécifications de compétences (`SKILL.md`), les règles de qualité, templates et formats attendus.
- **`ai-software-factory`** : Moteur d'exécution (LangGraph, FastAPI) et Studio visuel (React). Il ingère les `SKILL.md` via le `SkillRegistry` et injecte leurs instructions dans les prompts système des agents LLM.

Chaque compétence suit le standard déclaratif `SKILL.md` (frontmatter YAML + corps Markdown procédural).

---

## 2. Mode 1 — Autonome (Software Factory Seul)

Ce mode utilise les 8 compétences de démonstration déjà incluses dans `catalogs/skills/`.

### Avec Docker Compose

1. **Démarrer les conteneurs** :
   ```bash
   docker compose up -d
   ```

2. **Vérifier les compétences chargées** :
   ```bash
   curl -s http://localhost:8000/api/skills | jq '.[].name'
   ```
   *Compétences embarquées retournées :*
   - `Specification SDD`
   - `Architecture & Design`
   - `Technical Planning`
   - `Code Implementation`
   - `Code Review & Quality Gate`
   - `QA & Automated Testing`
   - `Security Audit & SAST`
   - `DevOps Deployment & CI/CD`

3. **Accéder à l'interface** :
   Ouvrez [http://localhost:5173](http://localhost:5173) pour visualiser les agents et concevoir vos workflows.

### En Développement Local (sans Docker)

1. **Lancer le backend** :
   ```bash
   cd backend
   uv sync
   uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

2. **Lancer le frontend** :
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

---

## 3. Mode 2 — Intégration Dynamique de `ai-sdlc-skills`

Dans ce mode, vous clonez le dépôt officiel [ai-sdlc-skills](https://github.com/fabricefo/ai-sdlc-skills) et le montez dans la Software Factory. Toute modification apportée aux `SKILL.md` est immédiatement répercutée en direct.

### Étape 1 : Cloner le référentiel de skills

Clonez `ai-sdlc-skills` au même niveau que le répertoire `ai-software-factory` :

```bash
# Se placer dans le répertoire parent de ai-software-factory
cd ..

# Cloner le dépôt des compétences SDLC
git clone https://github.com/fabricefo/ai-sdlc-skills.git
```

Votre arborescence ressemble à ceci :
```text
workspace/
├── ai-software-factory/
└── ai-sdlc-skills/
    └── skills/
        ├── feature-sdd-specify/
        ├── feature-sdd-plan/
        └── ...
```

---

### Option A — Avec Docker Compose (Recommandé)

Utilisez le fichier de surcharge `docker-compose.sdlc-skills.yml` déjà fourni :

1. **Démarrer la stack avec le volume monté** :
   ```bash
   cd ai-software-factory
   docker compose -f docker-compose.yml -f docker-compose.sdlc-skills.yml up -d
   ```

2. **Personnaliser le chemin (si différent)** :
   Par défaut, le fichier monte `../ai-sdlc-skills/skills`. Si vous l'avez cloné ailleurs, précisez la variable `SDLC_SKILLS_DIR` :
   ```bash
   SDLC_SKILLS_DIR=/chemin/vers/ai-sdlc-skills/skills docker compose -f docker-compose.yml -f docker-compose.sdlc-skills.yml up -d
   ```
   *(Ou définissez `SDLC_SKILLS_DIR` dans votre fichier `.env`)*.

3. **Vérifier les 12 compétences SDLC disponibles** :
   ```bash
   curl -s http://localhost:8000/api/skills | jq '.[].name'
   ```
   *Compétences chargées :*
   ```json
   "product-foundation-generator"
   "lot-foundation-generator"
   "feature-sdd-specify"
   "engineering-foundation-generator"
   "feature-sdd-plan"
   "feature-sdd-tasks"
   "feature-sdd-analyze"
   "feature-sdd-validate"
   "release-readiness"
   "sdd-gitlab-sync"
   "software-factory-handoff"
   "software-factory-orchestrator"
   ```

---

### Option B — En Développement Local (sans Docker)

Si vous exécutez le backend Python directement sur votre machine hôte :

1. **Définir la variable d'environnement `FACTORY_SKILLS_DIR`** :
   ```bash
   export FACTORY_SKILLS_DIR=$(realpath ../ai-sdlc-skills/skills)
   ```

2. **Démarrer le backend** :
   ```bash
   cd ai-software-factory/backend
   uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

---

### Option C — Synchronisation Statique (Release autonome)

Si vous souhaitez figer une version donnée des compétences dans le dépôt `ai-software-factory` sans dépendre d'un clone externe :

```bash
cd ai-software-factory

# Nettoyer et copier les compétences
rm -rf catalogs/skills/* backend/catalogs/skills/*
cp -r ../ai-sdlc-skills/skills/* catalogs/skills/
cp -r ../ai-sdlc-skills/skills/* backend/catalogs/skills/

# Reconstruire l'image Docker backend
docker compose build backend
docker compose up -d backend
```

---

## 4. Exploitation dans les Agents et les Workflows

### Déclarer une compétence sur un agent (`catalogs/agents/agent-po.json`)
```json
{
  "id": "agent-po",
  "name": "Product Owner",
  "role": "Product Owner & Business Analyst",
  "skills": [
    "product-foundation-generator",
    "lot-foundation-generator",
    "feature-sdd-specify"
  ],
  "llm_config": {
    "provider": "anthropic",
    "model": "claude-3-7-sonnet"
  }
}
```

### Surcharger une compétence sur une étape de workflow (`wf-sdlc.yaml`)
```yaml
nodes:
  - id: step_specification
    agent_id: agent-po
    name: "Feature SDD Specification"
    extra_skills:
      - "feature-sdd-specify"
    inputs: ["user_brief"]
    outputs: ["specification_sdd"]
```

Le composant `PromptComposer` résout automatiquement les compétences et injecte le Markdown complet du `SKILL.md` sous le titre `## Applicable Standard Operating Procedures (Skills):` lors de l'appel LLM.

---

## 5. Commandes de Diagnostic

- **Vérifier les compétences montées dans le conteneur** :
  ```bash
  docker compose exec backend ls -la /app/catalogs/skills
  ```

- **Tester le chargement Python via le SkillRegistry** :
  ```bash
  docker compose exec backend uv run python -c "
  from app.dependencies import get_skill_registry
  reg = get_skill_registry()
  print('Total skills détectés :', len(reg.list_skills()))
  for s in reg.list_skills():
      print(f' - {s.name}')
  "
  ```
