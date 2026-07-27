"""
重写脚本节点 - 根据用户指令调整当前脚本
"""
import json
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from langchain_core.messages import SystemMessage, HumanMessage
from coze_coding_utils.runtime_ctx.context import Context
from utils.llm import get_llm_client
from graphs.state_v2 import AdjustScriptNodeInput, AdjustScriptNodeOutput
from graphs.nodes.llm_node_utils import invoke_structured, load_llm_config, render_prompt


def adjust_script_node(
    state: AdjustScriptNodeInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AdjustScriptNodeOutput:
    """
    title: 脚本重写
    desc: 根据用户调整指令重写当前脚本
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
        questionnaire_content=state.questionnaire_content,
        current_script=(
            json.dumps(state.current_script.model_dump(), ensure_ascii=False)
            if state.current_script
            else "未单独提供；请从旧版问卷文本中的[当前文案]读取"
        ),
        top_content_list=json.dumps(state.top_content_list, ensure_ascii=False),
        content_preferences=json.dumps(state.content_preferences, ensure_ascii=False),
        adjustment_instruction=state.adjustment_instruction
    )
    
    # 初始化LLM客户端
    client = get_llm_client(ctx=ctx)
    
    # 构建消息
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt)
    ]
    
    return invoke_structured(client, messages, llm_config, AdjustScriptNodeOutput, config=config)
