from __future__ import annotations

from pathlib import Path

from edvistaar_app.providers.custom_provider import CustomProvider
from edvistaar_app.providers.deepseek_provider import DeepSeekProvider
from edvistaar_app.providers.ollama_provider import OllamaProvider
from edvistaar_app.providers.openai_provider import OpenAIProvider
from edvistaar_app.providers.openrouter_provider import OpenRouterProvider
from edvistaar_app.services.ai.base_provider import AIRequest, AISettings, ChatMessage, StreamControl
from edvistaar_app.services.ai.cache_manager import CacheManager
from edvistaar_app.services.ai.json_validator import JsonValidator
from edvistaar_app.services.ai.prompt_loader import PromptLoader
from edvistaar_app.services.ai.provider_factory import ProviderFactory


def test_provider_factory_loads_every_supported_provider() -> None:
    expected = {
        "openai": OpenAIProvider,
        "deepseek": DeepSeekProvider,
        "openrouter": OpenRouterProvider,
        "ollama": OllamaProvider,
        "custom": CustomProvider,
        "qwen": CustomProvider,
    }
    for name, provider_type in expected.items():
        settings = AISettings(provider=name, api_base_url="http://localhost:11434", model="llama3.1")
        assert isinstance(ProviderFactory.create(settings), provider_type)


def test_json_validator_repairs_common_llm_formatting() -> None:
    content = '```json\n{"summary": "ok", "next_steps": ["call"],}\n```'
    parsed = JsonValidator().parse(content, {"summary": str, "next_steps": list})
    assert parsed == {"summary": "ok", "next_steps": ["call"]}


def test_prompt_loader_injects_variables(tmp_path: Path) -> None:
    prompt = tmp_path / "analysis.md"
    prompt.write_text("Company={{company}} Market={{market}}", encoding="utf-8")
    assert PromptLoader(tmp_path).load("analysis", {"company": "Edvistaar", "market": "US"}) == "Company=Edvistaar Market=US"


def test_cache_manager_reuses_identical_payloads(tmp_path: Path) -> None:
    cache = CacheManager(tmp_path / "cache.json")
    key = cache.key_for({"prompt": "hello", "model": "x"})
    cache.set(key, {"content": "{}", "data": {"ok": True}})
    assert cache.get(key, ttl_seconds=60) == {"content": "{}", "data": {"ok": True}}


def test_stream_control_cancellation_flag() -> None:
    control = StreamControl()
    assert control.cancelled is False
    control.cancel()
    assert control.cancelled is True


def test_provider_payload_contains_role_content_without_slots_dict() -> None:
    provider = OpenAIProvider(AISettings(api_key="secret"))
    request = AIRequest((ChatMessage("user", "hi"),), "gpt-4o-mini", 0.2, 1.0, 20, 30)
    payload = provider._payload(request, stream=False)
    assert payload["messages"] == [{"role": "user", "content": "hi"}]
