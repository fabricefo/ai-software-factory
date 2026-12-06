# Agentic Software Factory Studio

## 1. Vision & Objectifs

**Agentic Software Factory Studio** est une plateforme intégrée pour modéliser, configurer, exécuter et superviser le cycle de développement logiciel (SDLC) multi-agents orchestré par **LangGraph**.

Inspirée visuellement de **LangGraph Studio** et **n8n**, elle offre une expérience **low-code** sans friction : les workflows, agents, compétences (*skills*) et outils (*MCP/tools*) sont configurables sans toucher au code Python.

### Objectifs Clés
- **Zéro-code Python pour l'utilisateur final** : DSL déclaratif (JSON/YAML) compilé dynamiquement vers LangGraph.
- **Rôles SDLC spécialisés & Collaboration** : PO, BA, Architect, Tech Lead, Developer, Code Reviewer, QA, Security, DevOps, SRE.
- **Boucles de correction intelligentes** : Réinjection contextuelle vers le Developer en cas d'échec (QA, Code Review, Security).
- **Control Plane visuel 3 panneaux** : Palette de composants, Canvas React Flow / XYFlow interactif, Inspecteur contextuel riche.
- **Standard SKILL.md** : Support natif du standard SKILL.md (frontmatter YAML, body Markdown, scripts, templates, références).
- **Gouvernance & Guardrails d'entreprise** : Human-in-the-loop (HITL) bloquant pour opérations sensibles / déploiements, sandboxing Docker, plafonds de budget, circuit breakers et traçabilité complète.

---

## 2. Découpage en 4 Phases

| Phase | Intitulé | Périmètre |
|---|---|---|
| **Phase 1** | **Socle (Foundation & Studio)** | Architecture, FastAPI backend, moteur de compilation LangGraph, Frontend React Flow (3 panneaux), Registres Agents & Skills (SKILL.md), configuration des nœuds, import/export JSON/YAML. |
| **Phase 2** | **Runtime & Execution** | Appels réels aux LLM (multi-fournisseurs & locaux), composition dynamique des prompts, persistance PostgreSQL/pgvector, interruptions Human-in-the-loop, streaming SSE temps réel, gestion des livrables et artifacts. |
| **Phase 3** | **Intégrations & Tooling** | Support Model Context Protocol (MCP), connecteurs Git (GitHub/GitLab), génération de code et PRs, exécution de tests en sandbox Docker, intégration CI/CD (GitHub Actions, Jenkins, SonarQube). |
| **Phase 4** | **Industrialisation & Gouvernance** | Parallélisme & sous-graphes complexes, multi-projets, RBAC, politiques de sécurité avancées, observabilité (OpenTelemetry, LangSmith, Prometheus, Grafana). |

---

## 3. Architecture Technique

### Frontend (Control Plane)
- **Framework** : React 18 / 19, TypeScript, Vite.
- **Graphe visuel** : `@xyflow/react` (React Flow), custom nodes, custom edges avec indicateurs d'état en direct.
- **UI & Style** : Tailwind CSS, `shadcn/ui`, `lucide-react`.
- **Éditeur de code/prompts** : Monaco Editor (`@monaco-editor/react`).
- **State Management** : Zustand.
- **Temps réel** : EventSource (SSE) pour le streaming des statuts de nœuds, logs et outputs.

### Backend (Engine & Orchestration)
- **Framework Web** : FastAPI, ASGI Uvicorn.
- **Typage & Validation** : Pydantic v2.
- **Moteur d'orchestration** : LangGraph (`StateGraph`, conditional edges, interrupts, checkpointers).
- **LLM Abstraction** : LangChain Core, support multi-fournisseurs (OpenAI, Anthropic, Mistral, Ollama/vLLM).
- **Persistance** : PostgreSQL + pgvector (avec fallback SQLite / MemorySaver pour développement local).
- **Standardisation des Skills** : Moteur de parsing et validation compatible `SKILL.md`.

---

## 4. Rôles SDLC du Workflow de Référence

1. **Product Owner** : Formalisation des epics, user stories, critères d'acceptation et priorisation.
2. **Business Analyst** : Spécifications détaillées, règles de gestion, cas limites et workflows métier.
3. **Software Architect** : Architecture système, ADRs, métamodèle, choix technologiques, contrats d'interface.
4. **Tech Lead** : Découpage technique, plan d'implémentation, conventions de code et attribution des tâches.
5. **Developer** : Implémentation du code source et des tests unitaires (TDD).
6. **Code Reviewer** : Revue statique de code, détection des antipatterns, respect des conventions et maintenabilité.
7. **QA Engineer** : Stratégie de test, tests fonctionnels, validation des critères d'acceptation et non-régression.
8. **Security Engineer** : Analyse de vulnérabilités, SAST/DAST, audit des dépendances, conformité et secrets.
9. **DevOps Engineer** : Dockerfile, Helm charts, pipelines CI/CD, manifests de déploiement et packaging.
10. **SRE** : Observabilité, SLO/SLA, métriques Prometheus, tableaux de bord Grafana, alertes et résilience.
