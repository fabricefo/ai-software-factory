# ADR-003: Résolution Dynamique des Agents et Compatibilité SKILL.md

## Statut
Accepté

## Contexte
Les agents ne doivent pas être codés en dur dans des classes Python distinctes. Ils doivent être définis par des métadonnées (Agent Registry), combinés dynamiquement avec des compétences standardisées (Skill Registry), et enrichis au niveau du nœud de workflow.

## Décision
1. **Format standard SKILL.md** :
   - Chaque compétence est stockée selon le format `SKILL.md` (frontmatter YAML avec nom, description, version, outils nécessaires, inputs/outputs ; et body Markdown détaillant les règles et heuristiques).
   - Un parser dédié lit, valide et convertit ce fichier en modèle Pydantic `SkillDefinition`.
2. **Héritage et Fusion Dédupliquée** :
   - Lorsqu'un nœud de type `Agent` est exécuté :
     $\text{Effective Skills} = \text{Agent.skills} \cup \text{Node.extra\_skills}$ (dédupliqué par nom de compétence).
3. **Prompt Composition Just-In-Time** :
   - Le `PromptComposer` assemble :
     a. Le prompt système de base de l'Agent.
     b. Les instructions consolidées des skills effectives résolues.
     c. Le contexte du run et les variables d'état (outputs des nœuds précédents).
     d. Les schémas d'entrée/sortie Pydantic pour contraindre la réponse structurée (Structured Output).

## Conséquences
- Découplage maximal : on peut améliorer un `SKILL.md` sans modifier ni l'agent ni le workflow.
- Réutilisabilité cross-workflows des agents et compétences.
