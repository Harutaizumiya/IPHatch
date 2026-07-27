import os
import json
from typing import Dict, List
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import ScriptGenerationInput, ScriptGenerationOutput


def script_generation_node(
    state: ScriptGenerationInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ScriptGenerationOutput:
    """
    title: 七天脚本生成
    desc: 基于策略报告和爆款公式权重，按七天节奏生成7条内容脚本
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
    
    # 将爆款分析转为字符串
    content_analysis_str = json.dumps(state.content_analysis, ensure_ascii=False)
    
    # 使用 Jinja2 模板渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render({
        "strategy_report": state.strategy_report,
        "content_analysis": content_analysis_str
    })
    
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
        temperature=llm_config.get("temperature", 0.7),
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
    seven_day_scripts: List[str] = []
    try:
        # 尝试提取 JSON 对象
        if "{" in response_content and "}" in response_content:
            json_start = response_content.index("{")
            json_end = response_content.rindex("}") + 1
            json_str = response_content[json_start:json_end]
            parsed_data = json.loads(json_str)
            
            # 检查是否是新的格式 {"scripts": [...]}
            if isinstance(parsed_data, dict) and "scripts" in parsed_data:
                scripts_list = parsed_data.get("scripts", [])
                if isinstance(scripts_list, list):
                    for script_item in scripts_list:
                        if isinstance(script_item, dict):
                            title = script_item.get("title", "")
                            content = script_item.get("content", "")
                            # 组合成最终格式
                            script_text = f"# {title}\n\n{content}"
                            seven_day_scripts.append(script_text)
                        else:
                            seven_day_scripts.append(str(script_item))
            else:
                # 旧格式：直接是数组
                if isinstance(parsed_data, list):
                    seven_day_scripts = [str(item) for item in parsed_data]
                else:
                    seven_day_scripts = [response_content]
        elif "[" in response_content and "]" in response_content:
            # 旧格式：JSON 数组
            json_start = response_content.index("[")
            json_end = response_content.rindex("]") + 1
            json_str = response_content[json_start:json_end]
            parsed_list = json.loads(json_str)
            if isinstance(parsed_list, list):
                seven_day_scripts = [str(item) for item in parsed_list]
            else:
                seven_day_scripts = [response_content]
        else:
            # 没有JSON格式，按分隔符拆分
            seven_day_scripts = response_content.split("\n---\n")
    except (json.JSONDecodeError, ValueError) as e:
        seven_day_scripts = [response_content]
    
    # 确保至少有7条脚本
    if len(seven_day_scripts) < 7:
        seven_day_scripts.extend([""] * (7 - len(seven_day_scripts)))
    
    return ScriptGenerationOutput(seven_day_scripts=seven_day_scripts[:7])