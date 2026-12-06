# Suivi de Progression - Agentic Software Factory Studio

## Statut Global
- **Phase active** : Phase 2 - Runtime & Exécution avancée (Phase 1 finalisée à 100%)
- **Dernière mise à jour** : 2026-12-06
- **État d'avancement** : Socle MVP validé de bout en bout (Backend LangGraph + Frontend React Flow). Phase 2 amorcée avec connecteurs multi-LLM, outputs structurés et Artifact Manager.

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

### Phase 2 : Runtime & Exécution Avancée - Amorcée
- [x] **T2.1 Connecteurs LLM Multi-Fournisseurs** : `LLMConnectorManager` supportant OpenAI, Anthropic, Mistral, Ollama/vLLM avec chaîne de fallback automatique et mock hermétique hors-ligne.
- [x] **T2.2 Structured Outputs Typés** : Modèles Pydantic pour livrables SDLC (`SpecificationOutput`, `ArchitectureOutput`, `TechPlanOutput`, `CodeReviewOutput`, `QAReportOutput`) et parsing JSON tolérant.
- [x] **T2.6 Backend Artifact Manager** : Persistance filesystem des livrables par run et API de consultation (`GET /api/runs/{id}/artifacts`, `GET /api/runs/{id}/artifacts/{id}`).
- [x] **Tests automatisés** : 14/14 tests passants (`pytest -v` en 2.37s).

---

## Feuille de Route pour la Reprise (Next Steps)
1. **T2.6 (Frontend)** : Intégrer l'affichage et la prévisualisation des artefacts (Markdown / JSON) dans `RunsView` et `RunModal` sur le frontend.
2. **T2.3** : Mettre en place la persistance asynchrone avec PostgreSQL / pgvector pour l'état d'exécution et le time-travel debugging.
3. **Phase 3** : Amorcer les intégrations outils (MCP, connecteurs Git GitHub/GitLab, Sandbox d'exécution sécurisée Docker).
