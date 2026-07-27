"""
每日内容工作流 V2 - 主图编排
通过 generation_mode 分流到三个独立节点
"""
from langgraph.graph import StateGraph, END
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state_v2 import (
    GlobalState,
    GraphInput,
    GraphOutput,
    ModeRouterInput
)
from graphs.nodes.weekly_plan_node import weekly_plan_node
from graphs.nodes.daily_script_node import daily_script_node
from graphs.nodes.adjust_script_node import adjust_script_node


def route_by_mode(state: ModeRouterInput) -> str:
    """
    根据 generation_mode 路由到不同节点
    """
    routes = {
        "weekly_plan": "周计划",
        "daily_script": "每日脚本",
        "adjust_script": "重写脚本",
    }
    try:
        return routes[state.generation_mode]
    except KeyError as exc:
        raise ValueError(f"不支持的 generation_mode: {state.generation_mode}") from exc


# 创建状态图
builder = StateGraph(GlobalState, input_schema=GraphInput, output_schema=GraphOutput)

# 添加节点 - 三个LLM节点
builder.add_node(
    "weekly_plan",
    weekly_plan_node,
    metadata={"type": "agent", "llm_cfg": "config/weekly_plan_llm_cfg.json"}
)
builder.add_node(
    "daily_script",
    daily_script_node,
    metadata={"type": "agent", "llm_cfg": "config/daily_script_llm_cfg.json"}
)
builder.add_node(
    "adjust_script",
    adjust_script_node,
    metadata={"type": "agent", "llm_cfg": "config/adjust_script_llm_cfg.json"}
)

# 添加条件边 - 从入口点根据模式路由
builder.add_conditional_edges(
    source="__start__",
    path=route_by_mode,
    path_map={
        "周计划": "weekly_plan",
        "每日脚本": "daily_script",
        "重写脚本": "adjust_script"
    }
)

# 三个分支都连接到结束节点
builder.add_edge("weekly_plan", END)
builder.add_edge("daily_script", END)
builder.add_edge("adjust_script", END)

# 编译图
main_graph = builder.compile()
