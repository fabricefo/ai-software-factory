"""Unit tests for multi-provider LLM connectors and structured SDLC outputs."""

import pytest
from app.schemas.common import LLMProvider
from app.schemas.agent import LLMConfig
from app.schemas.sdlc_outputs import (
    SpecificationOutput,
    ArchitectureOutput,
    TechPlanOutput,
    CodeReviewOutput,
    QAReportOutput,
    UserStoryItem,
)
from app.engine.llm_connectors import LLMConnectorManager


@pytest.mark.asyncio
async def test_llm_connector_fallback_chain_to_mock():
    """Verify that when no API keys are present, connector falls back gracefully to mock."""
    connector = LLMConnectorManager()
    config = LLMConfig(
        provider=LLMProvider.ANTHROPIC,
        model="claude-3-5-sonnet",
        temperature=0.2,
    )

    data, tokens, provider = await connector.invoke_with_fallback(
        config=config,
        system_prompt="You are a Product Owner",
        user_prompt="Define feature",
        output_schema=SpecificationOutput,
    )

    assert provider == "mock"
    assert data == {}
    assert tokens == 0


def test_llm_connector_parse_response_with_markdown_fences():
    """Verify JSON parsing strips markdown backticks and validates against Pydantic schema."""
    connector = LLMConnectorManager()
    raw_markdown = """```json
    {
        "title": "Auth Feature",
        "summary": "JWT authentication system",
        "user_stories": [
            {
                "id": "US-001",
                "title": "User login",
                "acceptance_criteria": ["Return 200 with JWT", "Return 401 on bad password"],
                "priority": "P0"
            }
        ],
        "non_functional_requirements": ["Response time < 100ms"],
        "status": "ready_for_architecture"
    }
    ```"""

    parsed = connector._parse_response(raw_markdown, SpecificationOutput)
    assert parsed["title"] == "Auth Feature"
    assert len(parsed["user_stories"]) == 1
    assert parsed["user_stories"][0]["id"] == "US-001"
    assert parsed["status"] == "ready_for_architecture"


def test_structured_sdlc_models_validation():
    """Verify all SDLC Pydantic schemas instantiate and validate correctly."""
    spec = SpecificationOutput(
        title="Payment Service",
        summary="Stripe Integration",
        user_stories=[
            UserStoryItem(id="US-101", title="Card Checkout", acceptance_criteria=["Success webhook received"])
        ],
    )
    assert spec.title == "Payment Service"
    assert spec.user_stories[0].priority == "P1"

    arch = ArchitectureOutput(
        architecture_pattern="Hexagonal Architecture",
        adrs=["ADR-001: Stripe SDK"],
        interfaces=["POST /api/v1/checkout"],
    )
    assert arch.architecture_pattern == "Hexagonal Architecture"

    plan = TechPlanOutput(
        estimated_effort="2 days",
        risk_assessment=["Stripe webhook signature validation"],
    )
    assert plan.status == "ready_for_development"

    review = CodeReviewOutput(
        decision="approved",
        score=9,
        positives=["Clean separation of concerns"],
        security_flag=False,
    )
    assert review.decision == "approved"

    qa = QAReportOutput(
        status="passed",
        tests_executed=42,
        passed_count=42,
        coverage_percentage=98.5,
    )
    assert qa.status == "passed"
    assert qa.coverage_percentage == 98.5
