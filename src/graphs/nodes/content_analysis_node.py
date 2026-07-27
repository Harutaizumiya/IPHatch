import os
import json
from typing import Dict, List
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import ContentAnalysisInput, ContentAnalysisOutput


def content_analysis_node(
    state: ContentAnalysisInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ContentAnalysisOutput:
    """
    title: 爆款文案分析
    desc: 分析客户提供的爆款文案，提炼爆款公式（6维度+S/A/B权重排位）。如果未提供爆款文案，则返回空分析结果。
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 检查是否有爆款文案
    if not state.top_content_list or len(state.top_content_list) == 0:
        # 未提供爆款文案，返回空分析结果
        return ContentAnalysisOutput(
            content_analysis={
                "has_content": False,
                "analysis": "客户未提供爆款文案，跳过爆款分析。将基于问卷信息直接生成策略报告。",
                "formula": {},
                "s_level_elements": []
            }
        )
    
    # 有爆款文案，进行分析
    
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
    
    # 将10篇文案合并为字符串用于渲染
    content_str = "\n\n---第{}篇---\n".format("{")
    for i, content in enumerate(state.top_content_list, 1):
        content_str += f"\n【第{i}篇】\n{content}\n"
    
    # 使用 Jinja2 模板渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render({"top_content_list": content_str})
    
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
        response_content = response_content.strip()
    elif isinstance(response.content, list):
        text_parts = []
        for item in response.content:
            if isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(item.get("text", ""))
            elif isinstance(item, str):
                text_parts.append(item)
        response_content = " ".join(text_parts).strip()
    
    # 尝试解析 JSON
    content_analysis: Dict = {}
    try:
        if "{" in response_content and "}" in response_content:
            json_start = response_content.index("{")
            json_end = response_content.rindex("}") + 1
            json_str = response_content[json_start:json_end]
            content_analysis = json.loads(json_str)
        else:
            content_analysis = {"raw_analysis": response_content}
    except (json.JSONDecodeError, ValueError) as e:
        content_analysis = {"raw_analysis": response_content, "parse_error": str(e)}
    
    return ContentAnalysisOutput(content_analysis=content_analysis)