"""A thinking model that spends the whole budget returns content=None (vLLM)."""
from core.silent_failure_guard import SilentFailureGuard, CallResult

RESPONSE = {"choices": [{"finish_reason": "length",
                         "message": {"content": None, "reasoning": "thinking..."}}],
            "usage": {"completion_tokens": 450}}


def test_handle_failure_accepts_none_content():
    assert SilentFailureGuard().handle_failure(RESPONSE, 450) == ("", "retry_required")


def test_call_result_turns_none_content_into_empty_text():
    assert CallResult.from_api_response(RESPONSE).content == ""
