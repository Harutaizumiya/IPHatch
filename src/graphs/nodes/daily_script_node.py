"""
每日脚本节点 - 生成当天完整拍摄脚本
"""
import json
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from langchain_core.messages import SystemMessage, HumanMessage
from coze_coding_utils.runtime_ctx.context import Context
from utils.llm import get_llm_client
from graphs.state_v2 import DailyScriptNodeInput, DailyScriptNodeOutput
from graphs.nodes.llm_node_utils import invoke_structured, load_llm_config, render_prompt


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
    
    cfg = load_llm_config(config["metadata"]["llm_cfg"])
    
    llm_config = cfg.get("config", {})
    sp = cfg.get("sp", "")
    up_template = cfg.get("up", "")
    
    # 渲染用户提示词模板
    user_prompt = render_prompt(
        up_template,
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
    
    return invoke_structured(client, messages, llm_config, DailyScriptNodeOutput, config=config)
