# ADR-002: Persistance d'État, Checkpoints et Reprise sur Incident

## Statut
Accepté

## Contexte
Les workflows multi-agents du SDLC peuvent durer plusieurs minutes à plusieurs heures et impliquent des étapes asynchrones (validation humaine, tests lourds, revues). Il est impératif de pouvoir persister chaque état, suspendre une exécution, reprendre après crash ou interruption humaine, et naviguer dans l'historique (time-travel debugging).

## Décision
1. Utilisation du pattern **Checkpointer** natif de LangGraph :
   - En environnement de test et développement local léger : `MemorySaver` ou `SqliteSaver` (fichier SQLite local `.storage/factory.db`).
   - En environnement de production / Docker : `AsyncPostgresSaver` connecté à PostgreSQL (`postgresql+psycopg_async://`).
2. À chaque transition de nœud, LangGraph persiste le snapshot d'état indexé par `(thread_id, checkpoint_ns, checkpoint_id)`.
3. Les artefacts volumineux (rapports de tests, diffs de code complets, binaires) ne sont pas stockés directement dans le state brut mais dans un **Artifact Manager** (système de fichiers local / S3), avec un pointeur (URI et hash) consigné dans le state.

## Conséquences
- Résilience native contre les pannes de processus.
- Auditabilité complète : possibilité de rejouer ou d'inspecter l'état exact du graphe à chaque nœud traversé.
