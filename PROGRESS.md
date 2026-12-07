# Suivi de Progression - Agentic Software Factory Studio

## Statut Global
- **Phase active** : Phase 3 - Intégrations & Tooling (Phase 1 & Phase 2 finalisées à 100%)
- **Dernière mise à jour** : 2026-12-07
- **État d'avancement** : Socle MVP et Runtime d'exécution validés de bout en bout (Backend LangGraph multi-LLM + Persistance & Time-Travel + Artifacts + Frontend Studio React Flow).

---

## Jalons Franchis

### Phase 1 : Socle (Foundation & Studio MVP) - 100% Validée
- [x] **2026-12-06** : Spécifications complètes dans `PROJECT.md`, métamodèle dans `docs/architecture/metamodel.md`, 5 ADRs fondateurs et backlog priorisé dans `TASKS.md`.
- [x] **2026-12-06** : Backend FastAPI avec modèles Pydantic v2 stricts (`Workflow`, `Node`, `Edge`, `Agent`, `Skill`, `RunState`).
- [x] **2026-12-06** : Registries découplés (`SkillRegistry` bidirectionnel `SKILL.md`, `AgentRegistry`, `WorkflowRegistry`).
- [x] **2026-12-06** : Moteur de compilation LangGraph (`WorkflowCompiler`) et d'exécution (`RunManager`, `NodeExecutor`).
- [x] **2026-12-06** : Catalogues de référence amorcés (8 agents spécialisés, 8 skills, workflow SDLC complet).
- [x] **2026-12-06** : Gestion native des interruptions Human-in-the-Loop (`interrupt()`, reprise avec `Command(resume=...)`), annulation de run et flux d'événements SSE.
- [x] **2026-12-06** : Frontend Studio React Flow complet avec layout 3 panneaux (palette drag & drop, canevas interactif `@xyflow/react`, inspecteur contextuel de nœud, modale de run, vues dédiées Agents / Skills / Runs). Build Vite de production validé.

### Phase 2 : Runtime & Exécution Avancée - 100% Validée
- [x] **T2.1 Connecteurs LLM Multi-Fournisseurs** : `LLMConnectorManager` supportant OpenAI, Anthropic, Mistral, Ollama/vLLM avec chaîne de fallback automatique et mock hermétique hors-ligne.
- [x] **T2.2 Structured Outputs Typés** : Modèles Pydantic pour livrables SDLC (`SpecificationOutput`, `ArchitectureOutput`, `TechPlanOutput`, `CodeReviewOutput`, `QAReportOutput`) et parsing JSON tolérant.
- [x] **T2.4 Human-in-the-Loop** : Pause, approbation, rejet et reprise d'exécution avec capture de motifs.
- [x] **T2.5 Streaming SSE Temps Réel** : `/api/runs/{id}/stream` avec événements typés d'état, de nœuds et de complétion.
- [x] **T2.6 Artifact Manager & Visualiseur Frontend** : Stockage structuré de livrables SDLC (JSON / Markdown), routes REST de consultation, onglet dédié dans `RunsView` et inspecteur `NodeInspector` avec prévisualisation et téléchargement.
- [x] **T2.3 Persistance Asynchrone & Time-Travel Debugging** : Provider unifié `CheckpointerProvider` (`AsyncSqliteSaver`, `AsyncPostgresSaver`, `MemorySaver`), endpoints d'historique de checkpoints, opérations de Fork (branchement de run depuis snapshot) et Replay (reprise avec injection d'état).
- [x] **Tests automatisés** : 18/18 tests unitaires et d'intégration backend passants (`pytest -v` en 3.7s) et build Vite frontend validé.

---

### Phase 3 : Intégrations & Tooling - En cours
- [x] **T3.1 Model Context Protocol (MCP)** : 
  - Moteur backend client unifié `MCPClientManager` supportant les transports `stdio` et `sse`.
  - Serveur MCP stdio local embarqué `sdlc-tools` (`app.engine.mcp.sdlc_server`) fournissant les outils `format_spec_markdown`, `lint_git_commit` et `compute_complexity_score`.
  - Découverte automatique des outils au démarrage FastAPI (`lifespan`) et persistance des configurations dans `catalogs/mcp_servers.json`.
  - Injection dynamique du bloc contextuel d'outils MCP dans le prompt système des agents via `PromptComposer` et `NodeExecutor`.
  - API REST `/api/mcp/servers`, `/api/mcp/tools`, `/api/mcp/call`.
  - Interface Studio complète : onglet de navigation dédié `McpView` (supervision des serveurs, formulaire d'ajout, exploration du catalogue des outils avec schémas JSON, runner de test interactif avec payload modifiable et inspection du résultat JSON) et sélection des outils MCP dans l'inspecteur d'agent `NodeInspector`.
- [x] **T3.2 Connecteurs Git (GitHub API / gh CLI, GitLab)** :
  - Moteur asynchrone sécurisé `GitConnector` (`backend/app/engine/git/connector.py`) sans injection shell (`create_subprocess_exec`), gérant l'inspection de status, clone, checkout/création de branches, staging/commits et push.
  - Gestion unifiée de l'ouverture de Pull Requests sécurisées avec détection automatique de la CLI GitHub (`gh pr create`), repli vers l'API REST GitHub (`httpx`), support GitLab REST et mode simulation offline transparent.
  - Endpoints REST FastAPI `/api/git/status`, `/api/git/clone`, `/api/git/branch`, `/api/git/commit`, `/api/git/push`, `/api/git/pr`.
  - Composant UI Studio `GitDeliveryPanel` intégré directement dans `RunsView` : visualisation de l'état du dépôt (branche, clean, commits), création de branche de livraison, commit automatique des livrables et ouverture de PRs en un clic.
- [x] **T3.3** : Moteur de Génération de Code TDD & Application de Patches Sécurisés :
  - Cycle TDD strict piloté par schéma `TDDCodeDeliveryOutput` (tests unitaires préalables et patches de code ciblés).
  - Moteur `PatchEngine` : confinement strict des chemins (anti path-traversal), stratégie de search-and-replace contextuelle (détection d'ambiguïté), validation syntaxique AST préalable (Python `ast.parse`, JSON `json.loads`), calcul de diffs unifiés et snapshots de rollback.
  - Garantie transactionnelle : exécution atomique de lot (zéro écriture sur disque en cas d'échec ou d'erreur de syntaxe).
  - API REST FastAPI sous `/api/tdd/*` (`/validate` dry-run, `/apply`, `/rollback`, `/prompt-template`, `/from-delivery`).
  - Interface Studio : composant `DiffViewer` (coloration syntaxique de diff, contrôles dry-run AST, application directe et rollback) et intégration dans `ArtifactViewerModal`.
- [x] **T3.4 Moteur d'Exécution de Tests en Sandbox Docker Isolée** :
  - Modélisation Pydantic v2 stricte (`TestFramework`, `TestStatus`, `TestCaseResult`, `ResourceLimits`, `SandboxExecutionRequest`, `SandboxExecutionResult`, `DockerDaemonStatus`).
  - Runner Docker hermétique éphémère (`DockerSandboxRunner`) : isolation réseau complète (`--network=none`), montage en lecture seule (`:ro`) du code source avec montage séparé en tmpfs ou répertoire éphémère, quotas stricts de ressources (mémoire RAM `--memory`, CPU `--cpus`, PIDs `--pids-limit`), timeout avec auto-destruction (`docker kill` & `docker rm -f`).
  - Fallback local sécurisé (`LocalSandboxRunner`) par sous-processus asynchrone non-bloquant avec gestion de timeout (`asyncio.wait_for`).
  - Parsers structurés (`PytestOutputParser`, `NpmTestOutputParser` pour Jest / Vitest) avec extraction fine des cas de tests, statut, durée, et tracebacks d'erreurs associés.
  - Façade unifiée `SandboxEngine` et archivage automatique des rapports d'exécution en tant qu'artefacts SDLC (`ArtifactType.TEST_REPORT`).
  - API REST FastAPI sous `/api/sandbox/*` (`/status`, `/run`, `/run-pytest`, `/run-npm`).
  - Composant Frontend Studio `SandboxTestRunner` intégré dans `RunsView` : badge de statut du daemon Docker, sélecteur de framework (Pytest, npm test, Jest, Vitest, personnalisé), configuration des quotas mémoire/CPU et réseau, affichage des métriques de synthèse, liste des cas de tests avec tracebacks dépliables et console STDOUT/STDERR.
- [x] **T3.5 Connecteurs CI/CD (GitHub Actions, Jenkins, SonarQube)** :
  - Modélisation Pydantic v2 stricte (`CIProvider`, `PipelineStatus`, `PipelineTriggerRequest`, `PipelineRun`, `PipelineLogs`, `SonarMetric`, `SonarQubeQualityGate`, `CIProviderStatus`, `WorkflowTemplateRequest`, `WorkflowTemplateResponse`).
  - Interface commune abstraite `BaseCIConnector` assurant l'extensibilité et le découplage des providers.
  - Connecteur `GitHubActionsConnector` : déclenchement de workflows via l'API REST GitHub (`workflow_dispatch`), suivi de l'avancement, annulation de runs, extraction des logs d'exécution, et simulation offline hermétique automatique si aucun jeton n'est configuré.
  - Connecteur `JenkinsConnector` : déclenchement de builds avec paramètres et authentification HTTP Basic / API Token, suivi de l'état de build dans la queue et l'exécuteur, extraction de console textuelle, annulation et mode simulation local transparent.
  - Connecteur `SonarQubeConnector` : interrogation de l'API SonarQube (`project_branches`, `qualitygates/project_status`, `measures/component`), extraction des métriques clés (couverture, bugs, vulnérabilités, code smells, hotspots de sécurité, dette technique) et simulation déterministe.
  - Façade unifiée `CICDManager` : orchestration multi-providers, génération de templates déclaratifs (YAML GitHub Actions et Jenkinsfile déclaratif) et archivage automatique des déclenchements et rapports de qualité en tant qu'artefacts SDLC (`DEPLOYMENT_MANIFEST`, `SECURITY_SCAN`).
  - Endpoints REST FastAPI sous `/api/cicd/*` (`/status`, `/trigger`, `/pipeline/{provider}/{run_id}`, `/pipeline/{provider}/{run_id}/logs`, `/pipeline/{provider}/{run_id}/cancel`, `/sonarqube/quality-gate`, `/templates/generate`).
  - Composant Frontend Studio `CICDIntegrationPanel` intégré dans `RunsView` : badges d'état des connecteurs, formulaire de déclenchement de pipelines avec paramètres JSON et création d'artefact, carte de supervision en temps réel du build (statut, conclusion, durée, lien externe, console de logs intégrée, annulation), et onglet SonarQube pour l'inspection de Quality Gate et grille de métriques.
- [x] **Tests automatisés** : 51/51 tests unitaires et d'intégration backend passants (`pytest -v`), build Vite frontend validé sans erreur.

---

## Feuille de Route pour la Reprise (Next Steps)
1. **Phase 4 - T4.1 Support des sous-graphes imbriqués et exécutions parallèles** (`Parallel` et `Join`).
2. **Phase 4 - T4.2 Multi-projets et isolation multi-tenant**.
