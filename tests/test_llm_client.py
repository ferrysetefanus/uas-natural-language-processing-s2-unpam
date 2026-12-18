"""Unit tests for UnifiedLLMClient (HF Inference API + Groq/Gemini fallback)."""

from __future__ import annotations

from src.llm_client import LLMClientError, UnifiedLLMClient, extract_json_object


def test_extract_json_object_variants() -> None:
    # Raw JSON
    assert extract_json_object('{"sku_id": "SKU-0001", "confidence": 0.95}') == {
        "sku_id": "SKU-0001",
        "confidence": 0.95,
    }
    # Markdown-fenced JSON
    fenced = 'Berikut hasilnya:\n```json\n{"status": "AUTO_MATCH", "ok": true}\n```\nSelesai.'
    assert extract_json_object(fenced) == {"status": "AUTO_MATCH", "ok": True}
    # Text-wrapped JSON without fence
    wrapped = 'Jawaban model: {"matched_sku_id": "NO_MATCH"} terima kasih.'
    assert extract_json_object(wrapped) == {"matched_sku_id": "NO_MATCH"}

    # Invalid JSON raises ValueError
    try:
        extract_json_object("tidak ada json di sini")
        raise AssertionError("Expected ValueError for non-JSON text")
    except ValueError:
        pass


def test_no_api_key_raises_clear_error() -> None:
    client = UnifiedLLMClient(hf_token="", groq_api_key="", gemini_api_key="")
    assert client.available_providers() == []
    try:
        client.generate_json("sys", "usr")
        raise AssertionError("Expected LLMClientError when no API keys are configured")
    except LLMClientError as exc:
        assert "HF_TOKEN" in str(exc)


def test_fallback_chain_from_hf_to_groq() -> None:
    client = UnifiedLLMClient(
        hf_token="dummy_hf",
        groq_api_key="dummy_groq",
        gemini_api_key="",
        max_retries=0,
    )
    assert len(client.available_providers()) == 2

    def _failing_hf(sys_p: str, usr_p: str, temp: float) -> str:
        raise RuntimeError("Simulated 429 rate limit on HF")

    def _working_groq(sys_p: str, usr_p: str, temp: float) -> str:
        return '```json\n{"matched_sku_id": "SKU-0001", "status": "AUTO_MATCH"}\n```'

    client._call_hf = _failing_hf  # type: ignore[method-assign]
    client._call_groq = _working_groq  # type: ignore[method-assign]

    res = client.generate_json("sys", "usr")
    assert res["matched_sku_id"] == "SKU-0001"
    assert client.last_provider_used.startswith("Groq:")


if __name__ == "__main__":
    test_extract_json_object_variants()
    test_no_api_key_raises_clear_error()
    test_fallback_chain_from_hf_to_groq()
    print("All Issue #5 unit tests passed!")
