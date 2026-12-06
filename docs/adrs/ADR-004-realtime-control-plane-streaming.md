# ADR-004: Télémétrie en Temps Réel et Streaming Control Plane via SSE

## Statut
Accepté

## Contexte
L'interface Control Plane (inspirée de LangGraph Studio et n8n) doit afficher en direct le déplacement du curseur d'exécution sur le graphe, la surbrillance des nœuds actifs, le statut de progression, les logs, les tokens générés et les notifications d'approbation humaine.

## Décision
1. Utilisation du protocole **Server-Sent Events (SSE)** via FastAPI (`GET /api/runs/{run_id}/stream`) :
   - Plus simple, léger et résilient que WebSocket pour du flux serveur vers client unidirectionnel avec reconnexion automatique (`EventSource`).
   - Les actions client (approbation, pause, reprise, annulation) sont des requêtes HTTP POST standard.
2. Structure des événements SSE :
   - `run_status` : Démarré, en pause, interrompu (HITL), terminé, en erreur.
   - `node_start` : Indication du nœud en cours d'exécution (déclenche l'animation de halo sur React Flow).
   - `node_log` : Flux de logs et appels d'outils textuels émis par l'agent.
   - `node_token` : Streaming des tokens LLM au fur et à mesure de la génération.
   - `node_finish` : Clôture du nœud avec statut (`success`, `failed`, `skipped`) et livrables produits.
   - `human_approval_required` : Événement spécial signalant une pause pour validation humaine avec formulaire contextuel.

## Conséquences
- Réactivité instantanée sans polling.
- Découplage propre entre le runtime asynchrone Python et le frontend React.
