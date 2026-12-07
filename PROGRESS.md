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

## Feuille de Route pour la Reprise (Next Steps)
1. **Phase 3 - T3.1 Protocole MCP (Model Context Protocol)** : Intégration du client MCP pour la découverte dynamique d'outils et de contextes.
2. **Phase 3 - T3.2 Connecteurs Git & GitHub** : Intégration des APIs Git/GitHub pour le versioning automatique de code, création de branches et PRs.
3. **Phase 3 - T3.3 Génération de code & Sandbox Docker** : Exécution isolée des tests de code généré en sandbox conteneurisée.
