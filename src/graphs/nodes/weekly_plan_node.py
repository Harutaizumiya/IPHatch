"""
周计划节点 - 规划连续7天的主题
"""
import json
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from langchain_core.messages import SystemMessage, HumanMessage
from coze_coding_utils.runtime_ctx.context import Context
from utils.llm import get_llm_client
from graphs.state_v2 import WeeklyPlanNodeInput, WeeklyPlanNodeOutput
from graphs.nodes.llm_node_utils import invoke_structured, load_llm_config, render_prompt


def weekly_plan_node(
    state: WeeklyPlanNodeInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> WeeklyPlanNodeOutput:
    """
    title: 周计划生成
    desc: 根据用户画像和偏好，规划连续7天的主题，不生成完整脚本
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
        plan_start_date=state.plan_start_date,
        plan_days=state.plan_days,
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
    
    result = invoke_structured(client, messages, llm_config, WeeklyPlanNodeOutput, config=config)
    if len(result.weekly_plan) != state.plan_days:
        raise ValueError(
            f"模型返回 {len(result.weekly_plan)} 条计划，预期 {state.plan_days} 条"
        )
    return result
