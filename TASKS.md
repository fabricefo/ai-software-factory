# Backlog Priorisé - Agentic Software Factory Studio

## Phase 1 : Socle (Foundation & Studio MVP) — *(Terminée le 2026-12-06)*

- [x] **T1.0** : Cadrage architectural, métamodèle, ADRs, initialisation des registres et backlog (**Fait**)
- [x] **T1.1** : Initialisation du Repository Git local & GitHub `fabricefo/ai-software-factory` (**Fait**)
- [x] **T1.2** : Backend - Modèles Pydantic du métamodèle (`Workflow`, `Node`, `Edge`, `Agent`, `Skill`, `Tool`, `RunState`) (**Fait**)
- [x] **T1.3** : Backend - Skill Registry avec parsing & validation bidirectionnelle du format `SKILL.md` (**Fait**)
- [x] **T1.4** : Backend - Agent Registry avec gestion CRUD, templates de prompts et politiques d'exécution (**Fait**)
- [x] **T1.5** : Backend - Moteur de compilation dynamique `WorkflowCompiler` (DSL JSON/YAML -> LangGraph `StateGraph`) (**Fait**)
- [x] **T1.6** : Backend - Initialisation du catalogue SDLC par défaut (8 Agents + 8 Skills clés + Workflow SDLC de référence `wf-sdlc-reference`) (**Fait**)
- [x] **T1.7** : Backend - API FastAPI (Endpoints Workflows, Agents, Skills, Runs, Checkpoints, Import/Export JSON/YAML) (**Fait**)
- [x] **T1.8** : Backend - Tests unitaires et d'intégration (Pydantic, Parser SKILL.md, Compilateur LangGraph, API FastAPI - 10/10 passants) (**Fait**)
- [x] **T1.9** : Frontend - Initialisation Vite + React 19 + TypeScript + Tailwind CSS v4 + Lucide + Zustand (**Fait**)
- [x] **T1.10** : Frontend - Layout Control Plane à 3 panneaux (Catalogue gauche, Canvas XYFlow centre, Inspecteur droite) (**Fait**)
- [x] **T1.11** : Frontend - Noeuds personnalisés React Flow (`AgentNode`, `ControlNode` : Start, End, Condition, Human Approval, Code Sandbox) avec connecteurs et statuts dynamiques (**Fait**)
- [x] **T1.12** : Frontend - Inspecteur contextuel de configuration de nœud (Agent, LLM config, Prompts, I/O, conditions, metadata workflow) (**Fait**)
- [x] **T1.13** : Frontend - Vues de gestion dédiées (`Navbar`, `StudioView`, `AgentsView`, `SkillsView`, `RunsView`) (**Fait**)
- [x] **T1.14** : Tranche verticale MVP - Connexion Frontend/Backend, exécution d'un graphe, streaming SSE, suivi visuel et validation de bout en bout (**Fait**)

---

## Phase 2 : Runtime & Exécution — *(En cours)*

- [x] **T2.1** : Connecteurs LLM réels (OpenAI, Anthropic, Mistral, Ollama/vLLM en local) avec fallback automatique et mock hermétique (**Fait le 2026-12-06**)
- [x] **T2.2** : `PromptComposer` & injection dynamique de contexte avec schémas de sortie typés (Structured Outputs Pydantic : Specification, Architecture, TechPlan, CodeReview, QAReport) (**Fait le 2026-12-06**)
- [x] **T2.4** : Gestion native des validations humaines (`interrupt()` LangGraph, validation HITL, reprise via `Command(resume=...)`) (**Fait le 2026-12-06**)
- [x] **T2.5** : Endpoint SSE FastAPI (`/api/runs/{id}/stream`) et récepteur frontend pour streaming temps réel (**Fait le 2026-12-06**)
- [x] **T2.6 (Backend)** : Artifact Manager (`/api/runs/{id}/artifacts`) pour persistance et consultation des livrables SDLC (**Fait le 2026-12-06**)
- [x] **T2.6 (Frontend)** : Visualiseur d'artefacts dans l'UI Studio (prévisualisation Markdown & JSON dans RunsView et NodeInspector) (**Fait le 2026-12-07**)
- [x] **T2.3** : Persistance asynchrone multi-backends (AsyncSqliteSaver, AsyncPostgresSaver, MemorySaver) et Time-Travel debugging (inspection de snapshots, fork de runs et replay avec overrides) (**Fait le 2026-12-07**)

---

## Phase 3 : Intégrations & Tooling

- [x] **T3.1** : Intégration du protocole Model Context Protocol (MCP) pour la découverte et l'exécution d'outils (client stdio/sse, serveur stdio SDLC `sdlc-tools`, injection de prompt automatique, API REST `/api/mcp/*`, onglet frontend dédié `McpView` avec testeur interactif et sélection des outils MCP dans le NodeInspector) (**Fait le 2026-12-07**)
- [x] **T3.2** : Connecteurs Git (GitHub API / gh CLI, GitLab) pour clonage, création de branches, commits automatisés et ouverture de PRs sécurisées (moteur asynchrone `GitConnector`, API REST `/api/git/*`, composant frontend `GitDeliveryPanel` intégré dans `RunsView` pour livraison directe) (**Fait le 2026-12-07**)
- [x] **T3.3** : Moteur de génération de code TDD et application de patches sécurisés (Cycle TDD strict, validation syntaxique AST Python/JSON, confinement anti path-traversal, application atomique transactionnelle, rollback automatique/manuel, endpoints REST `/api/tdd/*`, visualiseur interactif frontend `DiffViewer` avec simulation dry-run) (**Fait le 2026-12-07**)
- [x] **T3.4** : Exécution de tests dans une Sandbox Docker isolée (Pytest, npm test) avec capture des résultats (**Fait le 2026-12-07**)
- [x] **T3.5** : Connecteurs CI/CD (GitHub Actions, Jenkins, SonarQube) avec déclenchement de pipelines, suivi de build, extraction des logs de console, audit de Quality Gate, génération de manifests déclaratifs et composant Studio dédié (`CICDIntegrationPanel`) (**Fait le 2026-12-07**)

---

## Phase 4 : Industrialisation & Gouvernance

- [ ] **T4.1** : Support des sous-graphes imbriqués et exécutions parallèles (`Parallel` et `Join`)
- [ ] **T4.2** : Multi-projets et isolation multi-tenant
- [ ] **T4.3** : RBAC (Gestion des rôles : Admin, Architect, Lead, Operator, Viewer)
- [ ] **T4.4** : Observabilité complète avec exportateurs OpenTelemetry, LangSmith, Prometheus et Grafana
- [ ] **T4.5** : Packaging Docker Compose de production et documentation complète
