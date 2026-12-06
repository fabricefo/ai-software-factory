# Backlog Priorisé - Agentic Software Factory Studio

## Phase 1 : Socle (Foundation & Studio MVP) — *En cours*

- [x] **T1.0** : Cadrage architectural, métamodèle, ADRs, initialisation des registres et backlog (**Fait**)
- [ ] **T1.1** : Initialisation du Repository Git local & GitHub `fabricefo/ai-software-factory`
- [ ] **T1.2** : Backend - Modèles Pydantic du métamodèle (Workflow, Node, Edge, Agent, Skill, Tool, RunState)
- [ ] **T1.3** : Backend - Skill Registry avec parsing & validation bidirectionnelle du format `SKILL.md`
- [ ] **T1.4** : Backend - Agent Registry avec gestion CRUD, templates de prompts et politiques d'exécution
- [ ] **T1.5** : Backend - Moteur de compilation dynamique `WorkflowCompiler` (DSL JSON/YAML -> LangGraph `StateGraph`)
- [ ] **T1.6** : Backend - Initialisation du catalogue SDLC par défaut (10 Agents + Skills clés + Workflow SDLC de référence)
- [ ] **T1.7** : Backend - API FastAPI (Endpoints Workflows, Agents, Skills, Runs, Checkpoints, Import/Export JSON/YAML)
- [ ] **T1.8** : Backend - Tests unitaires et d'intégration (Pydantic, Parser SKILL.md, Compilateur LangGraph, API FastAPI)
- [ ] **T1.9** : Frontend - Initialisation Vite + React + TypeScript + Tailwind CSS + Lucide + Zustand
- [ ] **T1.10** : Frontend - Layout Control Plane à 3 panneaux (Catalogue gauche, Canvas XYFlow centre, Inspecteur droite)
- [ ] **T1.11** : Frontend - Noeuds personnalisés React Flow (Agent, Human Approval, Condition, Tool, Start, End) avec connecteurs et statuts
- [ ] **T1.12** : Frontend - Inspecteur de configuration de nœud (Agent, Skills associées, Prompts, I/O, conditions)
- [ ] **T1.13** : Frontend - Vues de gestion (Agents Registry, Skills Registry, Workflow Manager, Import/Export)
- [ ] **T1.14** : Tranche verticale MVP - Connexion Frontend/Backend, exécution d'un graphe, suivi visuel et validation de bout en bout

---

## Phase 2 : Runtime & Exécution

- [ ] **T2.1** : Connecteurs LLM réels (OpenAI, Anthropic, Mistral, Ollama/vLLM en local) avec fallback automatique
- [ ] **T2.2** : `PromptComposer` & injection dynamique de contexte avec schémas de sortie typés (Structured Output)
- [ ] **T2.3** : Persistance asynchrone avec PostgreSQL / pgvector et time-travel debugging
- [ ] **T2.4** : Gestion native des validations humaines (`interrupt()` LangGraph, formulaire d'approbation, reprise)
- [ ] **T2.5** : Endpoint SSE FastAPI (`/api/runs/{id}/stream`) et récepteur frontend pour streaming temps réel (statut, logs, tokens)
- [ ] **T2.6** : Artifact Manager pour stockage et consultation des livrables (specs, plans, diffs, rapports)

---

## Phase 3 : Intégrations & Tooling

- [ ] **T3.1** : Intégration du protocole Model Context Protocol (MCP) pour la découverte et l'exécution d'outils
- [ ] **T3.2** : Connecteurs Git (GitHub API / gh CLI, GitLab) pour clonage, création de branches et ouverture de PRs
- [ ] **T3.3** : Moteur de génération de code TDD et application de patches sécurisés
- [ ] **T3.4** : Exécution de tests dans une Sandbox Docker isolée (Pytest, npm test) avec capture des résultats
- [ ] **T3.5** : Connecteurs CI/CD (GitHub Actions, Jenkins, SonarQube)

---

## Phase 4 : Industrialisation & Gouvernance

- [ ] **T4.1** : Support des sous-graphes imbriqués et exécutions parallèles (`Parallel` et `Join`)
- [ ] **T4.2** : Multi-projets et isolation multi-tenant
- [ ] **T4.3** : RBAC (Gestion des rôles : Admin, Architect, Lead, Operator, Viewer)
- [ ] **T4.4** : Observabilité complète avec exportateurs OpenTelemetry, LangSmith, Prometheus et Grafana
- [ ] **T4.5** : Packaging Docker Compose de production et documentation complète
