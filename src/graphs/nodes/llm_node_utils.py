"""LLM 节点共享的配置、模板和结构化输出处理。"""
import inspect
import json
import logging
import os
from pathlib import Path
from typing import Any, Optional, TypeVar

from jinja2 import StrictUndefined, Template
from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig
from pydantic import BaseModel, ValidationError

logger = logging.getLogger(__name__)
ResponseModel = TypeVar("ResponseModel", bound=BaseModel)


class LLMOutputError(RuntimeError):
    """模型返回无法解析或不符合约定结构时抛出。"""


def load_llm_config(relative_path: str) -> dict[str, Any]:
    workspace = Path(os.getenv("COZE_WORKSPACE_PATH") or Path(__file__).resolve().parents[3])
    config_path = (workspace / relative_path).resolve()
    if workspace.resolve() not in config_path.parents:
        raise ValueError(f"LLM 配置路径超出工作目录: {relative_path}")
    if not config_path.is_file():
        raise FileNotFoundError(f"LLM 配置不存在: {config_path}")
    with config_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def render_prompt(template: str, **values: Any) -> str:
    return Template(template, undefined=StrictUndefined).render(**values)


def response_text(content: Any) -> str:
    if isinstance(content, str):
        return content.strip()
    if not isinstance(content, list):
        return ""

    parts: list[str] = []
    for item in content:
        if isinstance(item, str):
            parts.append(item)
        elif isinstance(item, dict) and item.get("type") == "text":
            parts.append(str(item.get("text", "")))
        elif getattr(item, "type", None) == "text":
            parts.append(str(getattr(item, "text", "")))
    return " ".join(part for part in parts if part).strip()


def _extract_json(text: str) -> Any:
    cleaned = text.strip()
    if cleaned.startswith("```") and cleaned.endswith("```"):
        first_newline = cleaned.find("\n")
        cleaned = cleaned[first_newline + 1 : -3].strip()

    decoder = json.JSONDecoder()
    for index, char in enumerate(cleaned):
        if char not in "[{":
            continue
        try:
            value, _ = decoder.raw_decode(cleaned[index:])
            return value
        except json.JSONDecodeError:
            continue
    raise ValueError("响应中没有合法 JSON")


def parse_structured_response(text: str, model: type[ResponseModel]) -> ResponseModel:
    try:
        return model.model_validate(_extract_json(text))
    except (ValueError, ValidationError) as exc:
        raise LLMOutputError(f"LLM 输出不符合 {model.__name__}: {exc}") from exc


def _client_accepts_config(client: Any) -> bool:
    """检测 client.invoke 是否接受 config 形参（DeepSeekClientAdapter 支持，CozeLLMClient 回退不支持）。"""
    try:
        sig = inspect.signature(client.invoke)
    except (ValueError, TypeError):
        return False
    return "config" in sig.parameters


def invoke_structured(
    client: Any,
    messages: list[Any],
    llm_config: dict[str, Any],
    response_model: type[ResponseModel],
    max_attempts: int = 2,
    config: Optional[RunnableConfig] = None,
) -> ResponseModel:
    """调用模型并校验输出；仅在结构错误时要求模型自行修复一次。

    config 透传给底层 ChatModel，使 LangGraph stream_mode="messages" 的 token 回调能触发。
    若 client 不接受 config 形参（CozeLLMClient 回退场景），则不传。
    """
    attempt_messages = list(messages)
    last_error: Exception | None = None
    accepts_config = _client_accepts_config(client)

    for attempt in range(1, max_attempts + 1):
        invoke_kwargs = {
            "messages": attempt_messages,
            "model": llm_config.get("model", "doubao-seed-1-8-251228"),
            "temperature": llm_config.get("temperature", 0.7),
            "max_completion_tokens": llm_config.get("max_completion_tokens", 4000),
        }
        if accepts_config and config is not None:
            invoke_kwargs["config"] = config
        response = client.invoke(**invoke_kwargs)
        try:
            return parse_structured_response(response_text(response.content), response_model)
        except LLMOutputError as exc:
            last_error = exc
            logger.warning("LLM 结构化输出校验失败（第 %s 次）: %s", attempt, exc)
            if attempt < max_attempts:
                schema = json.dumps(
                    response_model.model_json_schema(),
                    ensure_ascii=False,
                    separators=(",", ":"),
                )
                attempt_messages.extend(
                    [
                        response,
                        HumanMessage(
                            content=(
                                "上一条输出无法通过结构校验。请只返回修正后的合法 JSON，"
                                f"不要解释。JSON Schema：{schema}"
                            )
                        ),
                    ]
                )

    raise LLMOutputError(f"模型连续 {max_attempts} 次返回无效结构") from last_error
