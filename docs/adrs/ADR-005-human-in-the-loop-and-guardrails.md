# ADR-005: Validation Humaine (HITL), Sécurité et Guardrails

## Statut
Accepté

## Contexte
Le SDLC automatisé par des agents IA présente des risques opérationnels (commandes destructrices, déploiements prématurés, boucles infinies de retry, dérive de coûts de tokens). Une gouvernance rigoureuse et automatisable est requise.

## Décision
1. **Human-in-the-Loop (HITL) Natif** :
   - Tout nœud de type `Human Approval` (et par politique, tout déploiement en production ou opération destructive) déclenche une interruption LangGraph (`interrupt()`).
   - L'état est gelé dans le checkpointer. L'opérateur reçoit l'alerte sur le Control Plane avec les diffs, rapports QA et livrables à valider.
   - L'opérateur peut approuver, rejeter (avec feedback textuel) ou modifier les variables avant reprise.
2. **Circuit Breakers & Plafonds** :
   - **Compteur de boucles** : Maximum N retries de correction (par défaut 3) entre Developer et Reviewer/QA. Au-delà, escalade vers approbation humaine.
   - **Plafond budgétaire** : Seuil maximal de tokens et de coûts financiers par run (`token_budget`). Arrêt net si dépassé.
3. **Sandboxing des Outils et Exécutions de Code** :
   - Tout test unitaire ou script shell est exécuté dans un conteneur éphémère Docker isolé sans accès aux réseaux internes non autorisés.
4. **Sanitization et Détection d'Injection de Prompts** :
   - Filtre d'entrée/sortie systématique avant transmission aux modèles.

## Conséquences
- Zéro déploiement non supervisé en production.
- Contrôle strict des coûts et des dérives d'agents.
