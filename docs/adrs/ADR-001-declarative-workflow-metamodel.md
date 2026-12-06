# ADR-001: Métamodèle Déclaratif et Compilation Dynamique vers LangGraph

## Statut
Accepté

## Contexte
La plateforme Agentic Software Factory Studio vise à permettre la création, la modification et l'exécution de workflows multi-agents sans qu'aucun code Python ne soit écrit par l'utilisateur. L'utilisateur interagit via une interface graphique interactive (React Flow / XYFlow) ou importe des fichiers JSON/YAML.

## Décision
1. **Source de Vérité Unique** : La définition visuelle JSON / YAML du workflow est la source unique de vérité.
2. **Compilation Just-In-Time (JIT)** :
   - Un composant `WorkflowCompiler` convertit la structure `WorkflowDefinition` (liste de nœuds et arêtes) en une instance `StateGraph` de LangGraph.
   - Les nœuds de type `Agent` deviennent des nœuds exécutables LangGraph orchestrés par un `AgentExecutor`.
   - Les nœuds de type `Condition` se traduisent en `add_conditional_edges` avec évaluation sécurisée d'expressions.
   - Les nœuds `Human Approval` exploitent la fonctionnalité native `interrupt` de LangGraph pour figer l'exécution dans le checkpoint en attente d'un signal utilisateur.
3. **Immutabilité des Exécutions** :
   - Au moment de lancer un run (`POST /api/runs`), la configuration complète (workflow, agents résolus, versions de skills) est figée dans un snapshot immuable associé au `run_id`.

## Conséquences
- **Avantages** : Zéro déploiement ou redémarrage du backend lors de la modification d'un graphe. Les modifications sont instantanées.
- **Points d'attention** : Nécessite une validation stricte du schéma Pydantic et une détection de cycles non voulus lors de la compilation.
