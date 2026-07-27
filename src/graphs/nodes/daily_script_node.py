"""
每日脚本节点 - 生成当天完整拍摄脚本
"""
import os
import json
from typing import List, Dict, Any
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from langchain_core.messages import SystemMessage, HumanMessage
from coze_coding_utils.runtime_ctx.context import Context
from utils.llm import get_llm_client
from graphs.state_v2 import DailyScriptNodeInput, DailyScriptNodeOutput


def daily_script_node(
    state: DailyScriptNodeInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> DailyScriptNodeOutput:
    """
    title: 每日脚本生成
    desc: 根据当天计划生成一条完整的短视频拍摄脚本
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取LLM配置
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH"), config['metadata']['llm_cfg'])
    with open(cfg_file, 'r', encoding='utf-8') as f:
        cfg = json.load(f)
    
    llm_config = cfg.get("config", {})
    sp = cfg.get("sp", "")
    up_template = cfg.get("up", "")
    
    # 渲染用户提示词模板
    up_tpl = Template(up_template)
    user_prompt = up_tpl.render(
        target_date=state.target_date,
        daily_plan=json.dumps(state.daily_plan, ensure_ascii=False),
        questionnaire_content=state.questionnaire_content,
        top_content_list=json.dumps(state.top_content_list, ensure_ascii=False),
        content_preferences=json.dumps(state.content_preferences, ensure_ascii=False)
    )
    
    # 初始化LLM客户端
    client = get_llm_client(ctx=ctx)
    
    # 构建消息
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt)
    ]
    
    # 调用LLM
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-1-8-251228"),
        temperature=llm_config.get("temperature", 0.7),
        max_completion_tokens=llm_config.get("max_completion_tokens", 4000)
    )
    
    # 解析响应 - 安全处理content类型
    content = ""
    if isinstance(response.content, str):
        content = response.content.strip()
    elif isinstance(response.content, list):
        if response.content and isinstance(response.content[0], str):
            content = " ".join(response.content).strip()
        else:
            text_parts = [item.get("text", "") for item in response.content if isinstance(item, dict) and item.get("type") == "text"]
            content = " ".join(text_parts).strip()
    
    # 清理可能的Markdown包裹
    if content.startswith("```json"):
        content = content[7:]
    if content.startswith("```"):
        content = content[3:]
    if content.endswith("```"):
        content = content[:-3]
    content = content.strip()
    
    # 解析JSON
    try:
        result = json.loads(content)
        daily_script = result.get("daily_script", {})
    except json.JSONDecodeError:
        # 降级处理：返回空脚本
        daily_script = {"title": "", "content": ""}
    
    return DailyScriptNodeOutput(daily_script=daily_script)
