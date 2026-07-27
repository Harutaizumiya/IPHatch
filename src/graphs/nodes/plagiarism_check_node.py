import os
import json
from typing import List
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import PlagiarismCheckInput, PlagiarismCheckOutput


def plagiarism_check_node(
    state: PlagiarismCheckInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> PlagiarismCheckOutput:
    """
    title: 查重清零
    desc: 对合规通过的脚本逐句查重比对，确保零重合才交付。如果未提供爆款文案，则跳过查重直接通过。
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 检查是否有爆款文案（查重比对对象）
    if not state.top_content_list or len(state.top_content_list) == 0:
        # 未提供爆款文案，跳过查重，直接通过
        report_str = """## 查重清零报告

### 查重状态
⚠️ **跳过查重**

### 说明
客户未提供爆款文案，无比对对象，脚本直接通过。

### 已通过脚本
共 {count} 条脚本，无需查重，直接交付。

---
*注：建议后续提供历史爆款文案，以便进行查重比对，确保新生成内容与原有内容零重合。*
""".format(count=len(state.passed_scripts) if state.passed_scripts else 0)
        
        return PlagiarismCheckOutput(
            plagiarism_report=report_str,
            final_scripts=state.passed_scripts if state.passed_scripts else []
        )
    
    # 有爆款文案，进行查重比对
    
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
    
    # 将脚本和原文合并为字符串
    scripts_str = ""
    for i, script in enumerate(state.passed_scripts, 1):
        scripts_str += f"\n【新生成第{i}天脚本】\n{script}\n\n"
    
    original_str = ""
    for i, content in enumerate(state.top_content_list, 1):
        original_str += f"\n【原始第{i}篇】\n{content}\n\n"
    
    # 使用 Jinja2 模板渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render({
        "passed_scripts": scripts_str,
        "top_content_list": original_str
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
    
    # 尝试解析查重报告
    plagiarism_report = response_content
    final_scripts: List[str] = []
    
    try:
        if "{" in response_content and "}" in response_content:
            json_start = response_content.index("{")
            json_end = response_content.rindex("}") + 1
            json_str = response_content[json_start:json_end]
            result = json.loads(json_str)
            plagiarism_report = result.get("report", response_content)
            final_scripts = result.get("final_scripts", state.passed_scripts)
    except (json.JSONDecodeError, ValueError) as e:
        final_scripts = state.passed_scripts
    
    return PlagiarismCheckOutput(
        plagiarism_report=plagiarism_report,
        final_scripts=final_scripts
    )