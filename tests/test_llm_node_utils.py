from types import SimpleNamespace

import pytest
from langchain_core.messages import HumanMessage

from graphs.nodes.llm_node_utils import (
    LLMOutputError,
    invoke_structured,
    parse_structured_response,
    response_text,
)
from graphs.state_v2 import DailyScriptNodeOutput


class FakeClient:
    def __init__(self, contents):
        self.contents = iter(contents)
        self.calls = 0

    def invoke(self, **kwargs):
        self.calls += 1
        return SimpleNamespace(content=next(self.contents))


def test_parses_fenced_json_and_ignores_surrounding_text():
    result = parse_structured_response(
        '说明：\n```json\n{"daily_script":{"title":"标题","content":"正文"}}\n```',
        DailyScriptNodeOutput,
    )
    assert result.daily_script.title == "标题"


def test_response_text_supports_multimodal_message_parts():
    content = [{"type": "text", "text": "前半"}, {"type": "image", "url": "x"}, "后半"]
    assert response_text(content) == "前半 后半"


def test_invalid_output_is_retried_once():
    client = FakeClient(
        [
            "not json",
            '{"daily_script":{"title":"已修复","content":"完整内容"}}',
        ]
    )
    result = invoke_structured(
        client,
        [HumanMessage(content="生成脚本")],
        {},
        DailyScriptNodeOutput,
    )
    assert client.calls == 2
    assert result.daily_script.title == "已修复"


def test_repeated_invalid_output_raises_diagnostic_error():
    client = FakeClient(["{}", "{}"])
    with pytest.raises(LLMOutputError, match="连续 2 次"):
        invoke_structured(
            client,
            [HumanMessage(content="生成脚本")],
            {},
            DailyScriptNodeOutput,
        )
