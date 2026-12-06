# Registre des Décisions d'Architecture (ADR Log)

Ce document récapitule les décisions structurantes prises pour **Agentic Software Factory Studio**.

| Réf | Titre | Statut | Date | Impact |
|---|---|---|---|---|
| **ADR-001** | [Métamodèle Déclaratif & Compilation Dynamique LangGraph](docs/adrs/ADR-001-declarative-workflow-metamodel.md) | **Accepté** | 2026-12-06 | Découplage strict Node / Agent / Skill / Tool, DSL JSON/YAML comme source de vérité, compilation Just-In-Time vers `StateGraph`. |
| **ADR-002** | [Persistance d'État, Checkpoints et Reprise sur Incident](docs/adrs/ADR-002-state-persistence-and-checkpoints.md) | **Accepté** | 2026-12-06 | Checkpoints natifs LangGraph (`SqliteSaver` en local / `AsyncPostgresSaver` en prod), gestion externe des artefacts lourds. |
| **ADR-003** | [Résolution Dynamique des Agents et Compatibilité SKILL.md](docs/adrs/ADR-003-agent-skill-resolution-and-skill-md.md) | **Accepté** | 2026-12-06 | Standard `SKILL.md` (frontmatter YAML + Markdown body), fusion dédupliquée des compétences `Agent` + `Node`. |
| **ADR-004** | [Télémétrie Temps Réel et Streaming Control Plane via SSE](docs/adrs/ADR-004-realtime-control-plane-streaming.md) | **Accepté** | 2026-12-06 | Endpoint FastAPI SSE (`/api/runs/{id}/stream`), streaming des nœuds actifs, logs, tokens et demandes d'approbation. |
| **ADR-005** | [Validation Humaine (HITL), Sécurité et Guardrails](docs/adrs/ADR-005-human-in-the-loop-and-guardrails.md) | **Accepté** | 2026-12-06 | `interrupt()` LangGraph pour HITL, circuit breakers sur le nombre de boucles et tokens, sandboxing Docker pour les tests. |

---

## Décisions Opérationnelles & Stack

1. **Monorepo / Arborescence Claire** :
   - `backend/` : API FastAPI, LangGraph Engine, Registres, Compilateur, Checkpointers.
   - `frontend/` : Application React 18/19, TypeScript, Vite, Tailwind CSS, XYFlow, Zustand.
   - `catalogs/` : Catalogues par défaut pré-initialisés (Agents SDLC, Skills au format `SKILL.md`, Workflows de référence).
   - `docker-compose.yml` : Environnement complet avec Backend, Frontend, Postgres & Sandbox.
2. **Gestionnaire de dépendances Python** :
   - Utilisation de `uv` pour des temps d'installation ultra-rapides et gestion reproductible des virtualenvs.
3. **Repository GitHub** :
   - Création du repository `fabricefo/ai-software-factory` sur le profil de Fabrice, initialisé en **privé** par défaut (soumis à confirmation).
