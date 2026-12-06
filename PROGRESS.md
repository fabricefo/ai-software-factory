# Suivi de Progression - Agentic Software Factory Studio

## Statut Global
- **Phase active** : Phase 1 - Socle (Foundation & Studio MVP)
- **Dernière mise à jour** : 2026-12-06
- **État d'avancement** : Cadrage architectural terminé, initialisation du socle en cours.

---

## Jalons Franchis
- [x] **2026-12-06** : Rédaction des spécifications et du cadrage complet dans `PROJECT.md`.
- [x] **2026-12-06** : Définition formelle du métamodèle dans `docs/architecture/metamodel.md`.
- [x] **2026-12-06** : Rédaction des 5 ADRs fondateurs dans `docs/adrs/` et journalisation dans `DECISIONS.md`.
- [x] **2026-12-06** : Élaboration du backlog priorisé 4 phases dans `TASKS.md`.
- [x] **2026-12-06** : Initialisation du dépôt Git local (`/home/fabrice/ai-software-factory`).
- [x] Développement du socle backend (FastAPI, schemas Pydantic, Registries, Parser SKILL.md, Compilateur LangGraph, tests unitaires validés).
- [x] Amorçage des catalogues de référence (8 agents, 8 skills, workflow SDLC complet).
- [x] **2026-12-06** : Finalisation du backend et du moteur d'exécution (gestion des interruptions Human-in-the-Loop, annulation de run, flux SSE et suite complète de 10 tests unitaires & d'intégration validée).

---

## En Cours Immédiat (Sprint 1 - Tranche Verticale MVP)
- [x] Initialisation et synchronisation du repository GitHub `fabricefo/ai-software-factory`.
- [x] Test d'intégration bout-en-bout du compilateur, de l'API REST et de l'exécution sur le workflow SDLC de référence.
- [x] Étape 2 : Développement du frontend React Flow avec le layout 3 panneaux et l'inspecteur de nœud (Terminé le 2026-12-06).
  - Scaffold Vite + React 19 + TypeScript + Tailwind CSS v4.
  - Client REST + streaming temps réel SSE (`EventSource`) pour les runs et la télémétrie.
  - Store central Zustand (`useFactoryStore`) avec synchronisation réactive des nœuds et edges.
  - Layout Studio à 3 panneaux :
    - Gauche : Palette de composants (Nœuds de contrôle, Agents IA, Skills Hermes).
    - Centre : Canvas interactif React Flow (`@xyflow/react`) avec drag-and-drop, points de contrôle, mini-carte et barre d'outils d'exécution/approbation HITL.
    - Droite : Inspecteur contextuel de nœud (rôle, prompt, configuration LLM, compétences liées, conditions).
  - Navigation par onglets (Studio Visuel, Catalogue Agents, Skills Hermes SKILL.md, Historique Runs & Télémétrie).
  - Modale de déclenchement d'exécution avec paramétrage JSON.
  - Compilation de production validée avec succès (`npm run build`).
