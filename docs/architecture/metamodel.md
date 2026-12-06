# Métamodèle & Schémas Déclaratifs

Ce document définit les entités fondamentales et le format de spécification (JSON / YAML) d'**Agentic Software Factory Studio**.

---

## 1. Découplage Fondamental

Pour garantir la réutilisabilité et la composabilité, le métamodèle sépare strictement :
- **Node** : Unité d'exécution ou de routage dans un graphe de workflow.
- **Agent** : Profil cognitif doté d'un rôle, d'un modèle LLM, d'un prompt système et de compétences par défaut.
- **Skill** : Connaissance ou procédure procédurale autonome conforme au standard `SKILL.md`.
- **Tool / MCP** : Capacité d'action concrète (API, CLI, appel d'outil MCP ou sandbox).

---

## 2. Entité `AgentDefinition`

Définit un agent indépendant du workflow :

```json
{
  "id": "agent_developer",
  "name": "Full Stack Developer",
  "role": "Developer",
  "description": "Responsable de l'implémentation du code source et des tests unitaires",
  "version": "1.0.0",
  "llm_config": {
    "provider": "openai",
    "model": "gpt-4o",
    "temperature": 0.2,
    "max_tokens": 4096
  },
  "system_prompt": "Tu es un développeur expert...",
  "skills": ["tdd-best-practices", "python-fastapi"],
  "tools": ["file_write", "file_read", "run_pytest"],
  "mcp_servers": [],
  "input_schema": {
    "type": "object",
    "required": ["tasks", "plan"],
    "properties": {
      "tasks": { "type": "array" },
      "plan": { "type": "string" },
      "feedback": { "type": "string" }
    }
  },
  "output_schema": {
    "type": "object",
    "required": ["code_changes", "test_results", "status"],
    "properties": {
      "code_changes": { "type": "array" },
      "test_results": { "type": "object" },
      "status": { "type": "string", "enum": ["ready_for_review", "failed", "blocked"] }
    }
  },
  "retry_policy": {
    "max_retries": 3,
    "backoff_factor": 1.5
  },
  "timeout_seconds": 600,
  "token_budget": 50000
}
```

---

## 3. Entité `SkillDefinition` (conforme SKILL.md)

La structure d'une skill est bidirectionnelle : sérialisable en YAML/JSON ou fichier `SKILL.md` :

```markdown
---
name: code-review-security
description: Directives pour l'audit statique et l'analyse de sécurité des dépendances
version: 1.0.0
tags: [security, code-review, owasp]
author: Software Factory
inputs:
  code_diff: { type: string, description: "Diff Git complet des changements" }
outputs:
  security_audit: { type: object, description: "Rapport OWASP et vulnérabilités trouvées" }
tools:
  - semgrep_scan
  - pip_audit
---

# Instructions
Effectue une revue systématique contre le Top 10 OWASP...
```

---

## 4. Entité `WorkflowDefinition` (Source de Vérité du Graphe)

Représente le graphe complet, sérialisable en JSON/YAML et compatible avec React Flow :

```json
{
  "id": "wf_sdlc_feature",
  "name": "SDLC Feature Implementation",
  "version": "1.0.0",
  "description": "Workflow SDLC complet avec boucles de feedback et quality gates",
  "variables": {
    "max_correction_loops": 3,
    "require_human_prod_deploy": true
  },
  "nodes": [
    {
      "id": "node_start",
      "type": "Start",
      "name": "Initialisation du Feature Run",
      "position": { "x": 100, "y": 200 }
    },
    {
      "id": "node_po",
      "type": "Agent",
      "name": "Product Owner - Spécifications",
      "agent_id": "agent_product_owner",
      "extra_skills": ["spec-kit-formatting"],
      "config_overrides": {
        "temperature": 0.3
      },
      "position": { "x": 300, "y": 200 }
    },
    {
      "id": "node_human_spec_approval",
      "type": "Human Approval",
      "name": "Validation des Specs par l'Architecte ou Tech Lead",
      "description": "L'utilisateur ou le Lead doit valider les User Stories avant conception technique",
      "position": { "x": 550, "y": 200 }
    },
    {
      "id": "node_architect",
      "type": "Agent",
      "name": "Software Architect - Conception",
      "agent_id": "agent_architect",
      "position": { "x": 800, "y": 200 }
    },
    {
      "id": "node_dev",
      "type": "Agent",
      "name": "Developer - Implémentation",
      "agent_id": "agent_developer",
      "position": { "x": 1050, "y": 200 }
    },
    {
      "id": "node_quality_gate",
      "type": "Condition",
      "name": "Quality & Security Gate",
      "expression": "state.qa_status == 'passed' && state.security_status == 'passed' && state.review_status == 'approved'",
      "position": { "x": 1300, "y": 200 }
    },
    {
      "id": "node_end",
      "type": "End",
      "name": "Terminé",
      "position": { "x": 1600, "y": 200 }
    }
  ],
  "edges": [
    {
      "id": "edge_start_po",
      "source": "node_start",
      "target": "node_po"
    },
    {
      "id": "edge_po_approval",
      "source": "node_po",
      "target": "node_human_spec_approval"
    },
    {
      "id": "edge_approval_architect",
      "source": "node_human_spec_approval",
      "target": "node_architect",
      "condition": "status == 'approved'"
    },
    {
      "id": "edge_architect_dev",
      "source": "node_architect",
      "target": "node_dev"
    },
    {
      "id": "edge_gate_dev_retry",
      "source": "node_quality_gate",
      "target": "node_dev",
      "condition": "state.retry_count < state.max_retries && (state.review_status == 'rejected' || state.qa_status == 'failed')",
      "label": "Boucle de correction"
    },
    {
      "id": "edge_gate_success",
      "source": "node_quality_gate",
      "target": "node_end",
      "condition": "state.review_status == 'approved' && state.qa_status == 'passed'",
      "label": "Succès"
    }
  ]
}
```

---

## 5. Entité `RunExecutionState` & Checkpointing

Le schéma d'état partagé (`StateGraph`) :

```python
class SDLCState(TypedDict, total=False):
    # Contexte global du run
    run_id: str
    workflow_id: str
    iteration: int
    variables: dict[str, Any]
    
    # Livrables & Artifacts d'étapes
    specification: dict[str, Any]       # Produit par PO / BA
    architecture_design: dict[str, Any] # Produit par Architect
    tech_plan: dict[str, Any]           # Produit par Tech Lead
    code_diffs: list[dict[str, Any]]    # Produit par Developer
    code_review: dict[str, Any]         # Produit par Reviewer
    qa_report: dict[str, Any]           # Produit par QA
    security_report: dict[str, Any]     # Produit par Security
    deployment_plan: dict[str, Any]     # Produit par DevOps
    
    # Suivi d'état et Quality Gates
    review_status: str   # 'pending', 'approved', 'rejected'
    qa_status: str       # 'pending', 'passed', 'failed'
    security_status: str # 'pending', 'passed', 'failed'
    feedback_notes: list[str]
    
    # Métriques
    tokens_consumed: int
    estimated_cost: float
    audit_events: list[dict[str, Any]]
```
