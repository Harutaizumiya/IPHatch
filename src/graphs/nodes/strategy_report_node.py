import os
import json
from typing import Dict
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import StrategyReportInput, StrategyReportOutput


def strategy_report_node(
    state: StrategyReportInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> StrategyReportOutput:
    """
    title: 策略报告生成
    desc: 基于问卷解析和爆款分析，生成九大板块完整策略报告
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
    
    # 将数据转为 JSON 字符串
    parsed_data_str = json.dumps(state.parsed_data, ensure_ascii=False)
    
    # 检查是否有爆款分析结果
    has_content_analysis = state.content_analysis.get("has_content", False)
    if has_content_analysis:
        content_analysis_str = json.dumps(state.content_analysis, ensure_ascii=False)
    else:
        # 未提供爆款文案，使用简化说明
        content_analysis_str = "客户未提供爆款文案，将基于问卷信息直接生成策略报告。"
    
    # 使用 Jinja2 模板渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render({
        "parsed_data": parsed_data_str,
        "content_analysis": content_analysis_str,
        "has_content_analysis": has_content_analysis
    })
    
    # 初始化 LLM 客户端
    client = LLMClient(ctx=ctx)
    
    # 构建消息
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt)
    ]
    
    # 调用大模型（策略报告需要深度思考）
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-2-0-pro-260215"),
        temperature=llm_config.get("temperature", 0.3),
        thinking=llm_config.get("thinking", "enabled"),
        max_completion_tokens=llm_config.get("max_completion_tokens", 32768)
    )
    
    # 处理响应内容（策略报告为长文本，不解析JSON）
    strategy_report = ""
    if isinstance(response.content, str):
        strategy_report = response.content.strip()
    elif isinstance(response.content, list):
        text_parts = []
        for item in response.content:
            if isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(item.get("text", ""))
            elif isinstance(item, str):
                text_parts.append(item)
        strategy_report = " ".join(text_parts).strip()
    
    return StrategyReportOutput(strategy_report=strategy_report)