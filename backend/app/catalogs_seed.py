"""Initial seed script to populate SDLC Agents, SKILL.md catalogs, and the reference SDLC Workflow."""

import json
from pathlib import Path
import yaml

from app.schemas.agent import AgentDefinition, LLMConfig
from app.schemas.skill import SkillDefinition
from app.schemas.workflow import WorkflowDefinition, NodeDefinition, EdgeDefinition, NodeConfigOverrides
from app.schemas.common import NodeType, LLMProvider, Position


def seed_all():
    base_dir = Path(__file__).resolve().parent.parent.parent
    skills_dir = base_dir / "catalogs" / "skills"
    agents_dir = base_dir / "catalogs" / "agents"
    workflows_dir = base_dir / "catalogs" / "workflows"

    skills_dir.mkdir(parents=True, exist_ok=True)
    agents_dir.mkdir(parents=True, exist_ok=True)
    workflows_dir.mkdir(parents=True, exist_ok=True)

    print("Seeding Skills...")
    skills = [
        SkillDefinition(
            name="Specification SDD",
            description="Produce structured functional requirements, user stories, acceptance criteria, and edge cases.",
            metadata=SkillMetadata(category="requirements", tags=["sdd", "spec", "product"]),
            instructions="""# Specification SDD Guidelines
1. Analyze user requirements and business intent.
2. Formulate clear User Stories with Given/When/Then acceptance criteria.
3. Identify edge cases, security considerations, and out-of-scope items.
4. Output a structured JSON deliverable containing:
   - title
   - user_stories (id, title, acceptance_criteria, priority)
   - status: "ready_for_architecture"
"""
        ),
        SkillDefinition(
            id="skill-arch-design",
            name="Architecture & Design",
            description="Design software architecture, component boundaries, ADRs, and data models.",
            category="architecture",
            tags=["architecture", "adr", "design"],
            instructions="""# Software Architecture Guidelines
1. Select appropriate patterns (Hexagonal, Event-Driven, Microservices, Clean Architecture).
2. Author concrete Architecture Decision Records (ADRs).
3. Specify data models and interaction contracts between components.
4. Output structured JSON:
   - architecture_pattern
   - adrs: list of decisions
   - data_model: list of entities
   - status: "approved_by_architecture"
"""
        ),
        SkillDefinition(
            id="skill-tech-plan",
            name="Technical Planning",
            description="Decompose architectural designs into concrete, bite-sized executable work packages.",
            category="planning",
            tags=["planning", "tasks", "techlead"],
            instructions="""# Technical Planning Guidelines
1. Break down architecture and specifications into sequential tasks (Work Packages).
2. Define dependencies between tasks.
3. Output structured JSON:
   - work_packages: list of {task_id, name, files_to_touch}
   - estimated_effort
   - status: "ready_for_development"
"""
        ),
        SkillDefinition(
            id="skill-code-dev",
            name="Code Implementation",
            description="Write modular, tested code adhering to clean architecture and typing standards.",
            category="development",
            tags=["code", "python", "typescript"],
            instructions="""# Developer Guidelines
1. Implement the requested work packages with strict typing and unit tests.
2. Ensure backward compatibility and zero linting errors.
3. Output structured JSON:
   - files_modified: list of paths
   - diff_summary: explanation of changes
   - unit_tests_passed: boolean
   - status: "ready_for_review"
"""
        ),
        SkillDefinition(
            id="skill-code-review",
            name="Code Review & Quality Gate",
            description="Perform static analysis, logic review, and quality gate inspection on code diffs.",
            category="quality",
            tags=["review", "quality", "clean-code"],
            instructions="""# Code Review Guidelines
1. Inspect code diffs for bugs, anti-patterns, performance regressions, and readability.
2. If critical issues are found, set review_status to "rejected" with actionable comments.
3. If code meets quality standards, set review_status to "approved".
4. Output structured JSON:
   - review_status: "approved" | "rejected"
   - comments: list of feedback points
   - security_findings: list of findings
"""
        ),
        SkillDefinition(
            id="skill-qa-test",
            name="QA & Automated Testing",
            description="Execute automated test suites, verify acceptance criteria, and calculate coverage.",
            category="testing",
            tags=["qa", "tests", "coverage"],
            instructions="""# QA Testing Guidelines
1. Run all unit and integration tests against acceptance criteria.
2. Verify boundary conditions and failure scenarios.
3. Output structured JSON:
   - qa_status: "passed" | "failed"
   - tests_executed: integer
   - passed_count: integer
   - failed_count: integer
   - coverage_percent: float
"""
        ),
        SkillDefinition(
            id="skill-sec-audit",
            name="Security Audit & SAST",
            description="Scan code for OWASP Top 10 vulnerabilities, hardcoded secrets, and dependency CVEs.",
            category="security",
            tags=["security", "sast", "cve"],
            instructions="""# Security Audit Guidelines
1. Scan for hardcoded credentials, API keys, and insecure dependencies.
2. Verify cryptographic implementations (JWT tokens, password hashing).
3. Output structured JSON:
   - security_status: "passed" | "failed"
   - vulnerabilities_found: integer
   - sast_score: "A" | "B" | "C" | "F"
   - notes: summary of checks
"""
        ),
        SkillDefinition(
            id="skill-devops-deploy",
            name="DevOps Deployment & CI/CD",
            description="Generate CI/CD manifests, Docker images, and Kubernetes deployment descriptors.",
            category="devops",
            tags=["devops", "ci-cd", "docker", "k8s"],
            instructions="""# DevOps Deployment Guidelines
1. Prepare CI/CD pipeline and release manifests.
2. Confirm container build artifacts and deployment readiness.
3. Output structured JSON:
   - deployment_manifest: string
   - ci_pipeline: string
   - status: "deployment_ready"
"""
        ),
    ]

    for s in skills:
        skill_sub = skills_dir / s.name.lower().replace(" ", "-").replace("&", "and")
        skill_sub.mkdir(parents=True, exist_ok=True)
        file_path = skill_sub / "SKILL.md"
        file_path.write_text(s.to_skill_md(), encoding="utf-8")
        print(f"  + Saved skill: {s.name} -> {file_path}")

    print("\nSeeding Agents...")
    agents = [
        AgentDefinition(
            id="agent-po",
            name="Product Owner Agent",
            role="Product Owner",
            system_prompt="You are an expert Product Owner. You define features, translate business needs into user stories, and ensure value delivery.",
            llm_config=LLMConfig(provider=LLMProvider.OPENAI, model="gpt-4o-mini", temperature=0.3),
            skills=["Specification SDD"]
        ),
        AgentDefinition(
            id="agent-architect",
            name="Software Architect Agent",
            role="Software Architect",
            system_prompt="You are a Principal Software Architect. You define system architecture, ADRs, component contracts, and technical foundations.",
            llm_config=LLMConfig(provider=LLMProvider.OPENAI, model="gpt-4o-mini", temperature=0.2),
            skills=["Architecture & Design"]
        ),
        AgentDefinition(
            id="agent-techlead",
            name="Tech Lead Agent",
            role="Tech Lead",
            system_prompt="You are an experienced Tech Lead. You plan implementation, break down architectures into work packages, and guide development.",
            llm_config=LLMConfig(provider=LLMProvider.OPENAI, model="gpt-4o-mini", temperature=0.2),
            skills=["Technical Planning"]
        ),
        AgentDefinition(
            id="agent-developer",
            name="Senior Developer Agent",
            role="Senior Developer",
            system_prompt="You are a Senior Full Stack Software Engineer. You write clean, robust, well-tested code following technical specifications.",
            llm_config=LLMConfig(provider=LLMProvider.OPENAI, model="gpt-4o-mini", temperature=0.1),
            skills=["Code Implementation"]
        ),
        AgentDefinition(
            id="agent-reviewer",
            name="Code Reviewer Agent",
            role="Code Reviewer",
            system_prompt="You are a meticulous Code Reviewer. You audit code for quality, adherence to specs, design patterns, and maintainability.",
            llm_config=LLMConfig(provider=LLMProvider.OPENAI, model="gpt-4o-mini", temperature=0.1),
            skills=["Code Review & Quality Gate"]
        ),
        AgentDefinition(
            id="agent-qa",
            name="QA Engineer Agent",
            role="QA Engineer",
            system_prompt="You are a Quality Assurance Automation Engineer. You run and validate automated tests against business requirements.",
            llm_config=LLMConfig(provider=LLMProvider.OPENAI, model="gpt-4o-mini", temperature=0.1),
            skills=["QA & Automated Testing"]
        ),
        AgentDefinition(
            id="agent-security",
            name="Security Engineer Agent",
            role="Security Engineer",
            system_prompt="You are a Cybersecurity and DevSecOps Engineer. You audit code, dependencies, and configuration for vulnerabilities.",
            llm_config=LLMConfig(provider=LLMProvider.OPENAI, model="gpt-4o-mini", temperature=0.1),
            skills=["Security Audit & SAST"]
        ),
        AgentDefinition(
            id="agent-devops",
            name="DevOps & SRE Agent",
            role="DevOps Engineer",
            system_prompt="You are a DevOps and SRE Engineer. You manage CI/CD pipelines, containerization, deployments, and observability.",
            llm_config=LLMConfig(provider=LLMProvider.OPENAI, model="gpt-4o-mini", temperature=0.2),
            skills=["DevOps Deployment & CI/CD"]
        )
    ]

    for a in agents:
        agent_file = agents_dir / f"{a.id}.json"
        agent_file.write_text(a.model_dump_json(indent=2), encoding="utf-8")
        print(f"  + Saved agent: {a.name} -> {agent_file}")

    print("\nSeeding Reference SDLC Workflow...")
    # Reference SDLC Workflow:
    # START -> PO -> Architect -> TechLead -> Developer -> Reviewer (Conditional)
    # If Reviewer != approved -> Developer (loop back)
    # If Reviewer approved -> QA -> Security -> Human Approval -> DevOps -> END
    wf = WorkflowDefinition(
        id="wf-sdlc-reference",
        name="SDLC Reference Workflow",
        description="End-to-end SDLC pipeline with automated code review loop, QA, security checks, and Human-in-the-loop gate before deployment.",
        version="1.0.0",
        variables={"project_name": "ai-software-factory", "target_env": "production"},
        nodes=[
            NodeDefinition(
                id="node-start",
                name="Start",
                type=NodeType.START,
                position=Position(x=100, y=250)
            ),
            NodeDefinition(
                id="node-po",
                name="Product Owner",
                type=NodeType.AGENT,
                agent_id="agent-po",
                position=Position(x=280, y=250)
            ),
            NodeDefinition(
                id="node-architect",
                name="Software Architect",
                type=NodeType.AGENT,
                agent_id="agent-architect",
                position=Position(x=480, y=250)
            ),
            NodeDefinition(
                id="node-techlead",
                name="Tech Lead",
                type=NodeType.AGENT,
                agent_id="agent-techlead",
                position=Position(x=680, y=250)
            ),
            NodeDefinition(
                id="node-dev",
                name="Developer",
                type=NodeType.AGENT,
                agent_id="agent-developer",
                position=Position(x=880, y=250)
            ),
            NodeDefinition(
                id="node-reviewer",
                name="Code Reviewer",
                type=NodeType.AGENT,
                agent_id="agent-reviewer",
                position=Position(x=1080, y=250)
            ),
            NodeDefinition(
                id="node-qa",
                name="QA Engineer",
                type=NodeType.AGENT,
                agent_id="agent-qa",
                position=Position(x=1280, y=250)
            ),
            NodeDefinition(
                id="node-security",
                name="Security Engineer",
                type=NodeType.AGENT,
                agent_id="agent-security",
                position=Position(x=1480, y=250)
            ),
            NodeDefinition(
                id="node-approval",
                name="Production Approval",
                type=NodeType.HUMAN_APPROVAL,
                human_approval_message="Validate SDLC deliverables before triggering DevOps deployment.",
                position=Position(x=1680, y=250)
            ),
            NodeDefinition(
                id="node-devops",
                name="DevOps & Deploy",
                type=NodeType.AGENT,
                agent_id="agent-devops",
                position=Position(x=1880, y=250)
            ),
            NodeDefinition(
                id="node-end",
                name="End",
                type=NodeType.END,
                position=Position(x=2080, y=250)
            ),
        ],
        edges=[
            EdgeDefinition(id="e-start-po", source="node-start", target="node-po"),
            EdgeDefinition(id="e-po-arch", source="node-po", target="node-architect"),
            EdgeDefinition(id="e-arch-lead", source="node-architect", target="node-techlead"),
            EdgeDefinition(id="e-lead-dev", source="node-techlead", target="node-dev"),
            EdgeDefinition(id="e-dev-rev", source="node-dev", target="node-reviewer"),
            # Conditional loop edge back to Dev if rejected
            EdgeDefinition(
                id="e-rev-dev-retry",
                source="node-reviewer",
                target="node-dev",
                condition="state.review_status == 'rejected'",
                label="Correction Loop"
            ),
            # Transition to QA if review approved
            EdgeDefinition(
                id="e-rev-qa",
                source="node-reviewer",
                target="node-qa",
                condition="state.review_status == 'approved'",
                is_default=True,
                label="Review Approved"
            ),
            EdgeDefinition(id="e-qa-sec", source="node-qa", target="node-security"),
            EdgeDefinition(id="e-sec-appr", source="node-security", target="node-approval"),
            EdgeDefinition(id="e-appr-devops", source="node-approval", target="node-devops"),
            EdgeDefinition(id="e-devops-end", source="node-devops", target="node-end"),
        ]
    )

    wf_json_file = workflows_dir / f"{wf.id}.json"
    wf_json_file.write_text(wf.model_dump_json(indent=2), encoding="utf-8")
    print(f"  + Saved reference workflow JSON: {wf_json_file}")

    wf_yaml_file = workflows_dir / f"{wf.id}.yaml"
    wf_yaml_file.write_text(
        yaml.dump(wf.model_dump(mode="json"), sort_keys=False, allow_unicode=True),
        encoding="utf-8"
    )
    print(f"  + Saved reference workflow YAML: {wf_yaml_file}")

    print("\nCatalogs successfully seeded!")


if __name__ == "__main__":
    seed_all()
