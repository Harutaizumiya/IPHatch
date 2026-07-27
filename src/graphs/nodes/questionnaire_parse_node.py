import os
import json
from typing import Dict
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import QuestionnaireParseInput, QuestionnaireParseOutput


def questionnaire_parse_node(
    state: QuestionnaireParseInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> QuestionnaireParseOutput:
    """
    title: 问卷解析
    desc: 解析IP孵化诊断问卷（15个字段），提取基础画像数据
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取大模型配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH"),
        config.get("metadata", {}).get("llm_cfg", "")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 使用 Jinja2 模板渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render({"questionnaire_content": state.questionnaire_content})
    
    # 初始化 LLM 客户端
    client = LLMClient(ctx=ctx)
    
    # 构建消息
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt)
    ]
    
    # 调用大模型
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-2-0-lite-260215"),
        temperature=llm_config.get("temperature", 0.3),
        max_completion_tokens=llm_config.get("max_completion_tokens", 32768)
    )
    
    # 处理响应内容
    response_content = ""
    if isinstance(response.content, str):
        response_content = response.content.strip()
    elif isinstance(response.content, list):
        text_parts = []
        for item in response.content:
            if isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(item.get("text", ""))
            elif isinstance(item, str):
                text_parts.append(item)
        response_content = " ".join(text_parts).strip()
    
    # 尝试解析 JSON
    parsed_data: Dict = {}
    try:
        if "{" in response_content and "}" in response_content:
            json_start = response_content.index("{")
            json_end = response_content.rindex("}") + 1
            json_str = response_content[json_start:json_end]
            parsed_data = json.loads(json_str)
        else:
            parsed_data = {"raw_content": response_content}
    except (json.JSONDecodeError, ValueError) as e:
        parsed_data = {"raw_content": response_content, "parse_error": str(e)}
    
    return QuestionnaireParseOutput(parsed_data=parsed_data)