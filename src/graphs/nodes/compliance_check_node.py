import os
import json
from typing import List
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import ComplianceCheckInput, ComplianceCheckOutput


def compliance_check_node(
    state: ComplianceCheckInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ComplianceCheckOutput:
    """
    title: 合规自检
    desc: 对七天脚本进行10项合规检查，输出合规报告和修正建议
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
    
    # 将脚本列表合并为字符串
    scripts_str = ""
    for i, script in enumerate(state.seven_day_scripts, 1):
        scripts_str += f"\n【第{i}天脚本】\n{script}\n\n"
    
    # 使用 Jinja2 模板渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render({"seven_day_scripts": scripts_str})
    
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
    
    # 尝试解析合规报告
    compliance_report = response_content
    passed_scripts: List[str] = []
    
    try:
        if "{" in response_content and "}" in response_content:
            json_start = response_content.index("{")
            json_end = response_content.rindex("}") + 1
            json_str = response_content[json_start:json_end]
            result = json.loads(json_str)
            compliance_report = result.get("report", response_content)
            passed_scripts = result.get("passed_scripts", state.seven_day_scripts)
    except (json.JSONDecodeError, ValueError) as e:
        passed_scripts = state.seven_day_scripts
    
    return ComplianceCheckOutput(
        compliance_report=compliance_report,
        passed_scripts=passed_scripts
    )