"""Multi-provider LLM connectors with automatic fallback and structured output parsing."""

import json
import logging
import os
from typing import Any, Dict, Optional, Tuple, Type
from pydantic import BaseModel

from app.schemas.common import LLMProvider
from app.schemas.agent import LLMConfig

logger = logging.getLogger("factory.llm")


class LLMConnectorManager:
    """Manages connections to multiple LLM providers with automatic fallback chains."""

    def __init__(self):
        self.default_ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
        self.default_mistral_base_url = os.getenv("MISTRAL_BASE_URL", "https://api.mistral.ai/v1")

    async def invoke_with_fallback(
        self,
        config: LLMConfig,
        system_prompt: str,
        user_prompt: str,
        output_schema: Optional[Type[BaseModel]] = None,
        fallback_chain: Optional[list[LLMProvider]] = None,
    ) -> Tuple[Dict[str, Any], int, str]:
        """
        Attempt to call primary provider. On failure or missing credentials,
        try next providers in fallback_chain. Returns (output_dict, tokens_used, provider_name).
        """
        providers_to_try = [config.provider]
        if fallback_chain:
            for p in fallback_chain:
                if p not in providers_to_try:
                    providers_to_try.append(p)
        else:
            # Default sensible fallback chain
            if config.provider == LLMProvider.ANTHROPIC:
                providers_to_try.extend([LLMProvider.OPENAI, LLMProvider.OLLAMA])
            elif config.provider == LLMProvider.OPENAI:
                providers_to_try.extend([LLMProvider.ANTHROPIC, LLMProvider.MISTRAL, LLMProvider.OLLAMA])
            elif config.provider == LLMProvider.MISTRAL:
                providers_to_try.extend([LLMProvider.OPENAI, LLMProvider.OLLAMA])
            elif config.provider == LLMProvider.OLLAMA:
                providers_to_try.extend([LLMProvider.OPENAI])

        errors = []
        for provider in providers_to_try:
            try:
                res, tokens = await self._invoke_single_provider(
                    provider=provider,
                    model=config.model,
                    temperature=config.temperature,
                    max_tokens=config.max_tokens,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    output_schema=output_schema,
                )
                if res is not None:
                    return res, tokens, provider.value
            except Exception as e:
                errors.append(f"{provider.value}: {str(e)}")
                logger.warning(f"[LLMConnector] Provider {provider.value} failed: {e}")

        # All providers failed or not configured -> signal caller to use structured mock
        logger.info(f"[LLMConnector] All remote providers failed ({', '.join(errors)}). Using structured fallback.")
        return {}, 0, "mock"

    async def _invoke_single_provider(
        self,
        provider: LLMProvider,
        model: str,
        temperature: float,
        max_tokens: int,
        system_prompt: str,
        user_prompt: str,
        output_schema: Optional[Type[BaseModel]] = None,
    ) -> Tuple[Optional[Dict[str, Any]], int]:
        """Invoke a specific LLM provider if credentials or endpoints are available."""

        if provider == LLMProvider.OPENAI:
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                return None, 0

            from langchain_openai import ChatOpenAI
            from langchain_core.messages import SystemMessage, HumanMessage

            llm = ChatOpenAI(
                model=model if not model.startswith("claude") else "gpt-4o-mini",
                temperature=temperature,
                max_tokens=max_tokens,
                api_key=api_key,
            )
            response = await llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ])
            tokens = response.response_metadata.get("token_usage", {}).get("total_tokens", 350)
            return self._parse_response(response.content, output_schema), tokens

        elif provider == LLMProvider.ANTHROPIC:
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                return None, 0

            from langchain_anthropic import ChatAnthropic
            from langchain_core.messages import SystemMessage, HumanMessage

            llm = ChatAnthropic(
                model=model if "claude" in model else "claude-3-5-sonnet-latest",
                temperature=temperature,
                max_tokens=max_tokens,
                api_key=api_key,
            )
            response = await llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ])
            tokens = response.usage_metadata.get("total_tokens", 350) if hasattr(response, "usage_metadata") else 350
            return self._parse_response(response.content, output_schema), tokens

        elif provider == LLMProvider.MISTRAL:
            api_key = os.getenv("MISTRAL_API_KEY")
            if not api_key:
                return None, 0

            from langchain_openai import ChatOpenAI
            from langchain_core.messages import SystemMessage, HumanMessage

            llm = ChatOpenAI(
                base_url=self.default_mistral_base_url,
                api_key=api_key,
                model="mistral-large-latest",
                temperature=temperature,
                max_tokens=max_tokens,
            )
            response = await llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ])
            tokens = response.response_metadata.get("token_usage", {}).get("total_tokens", 300)
            return self._parse_response(response.content, output_schema), tokens

        elif provider == LLMProvider.OLLAMA:
            import httpx
            # Quick healthcheck to see if Ollama or local vLLM server is responding
            try:
                async with httpx.AsyncClient(timeout=2.0) as client:
                    health = await client.get(f"{self.default_ollama_base_url.replace('/v1', '')}/api/tags")
                    if health.status_code != 200:
                        return None, 0
            except Exception:
                return None, 0

            from langchain_openai import ChatOpenAI
            from langchain_core.messages import SystemMessage, HumanMessage

            llm = ChatOpenAI(
                base_url=self.default_ollama_base_url,
                api_key="ollama",  # dummy key required by ChatOpenAI
                model=model if model not in ["gpt-4o", "claude-3-5-sonnet"] else "llama3.2:latest",
                temperature=temperature,
                max_tokens=max_tokens,
            )
            response = await llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt),
            ])
            return self._parse_response(response.content, output_schema), 200

        return None, 0

    def _parse_response(
        self,
        content: str,
        output_schema: Optional[Type[BaseModel]] = None,
    ) -> Dict[str, Any]:
        """Safely parse JSON response and validate against schema if provided."""
        text = content.strip()
        # Handle markdown fences
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()

        try:
            data = json.loads(text)
            if output_schema:
                validated = output_schema(**data)
                return validated.model_dump()
            return data
        except Exception:
            return {"raw_output": content, "status": "completed"}
