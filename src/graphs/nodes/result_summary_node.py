import os
import json
from typing import List
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import ResultSummaryInput, ResultSummaryOutput


def result_summary_node(
    state: ResultSummaryInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ResultSummaryOutput:
    """
    title: 结果汇总
    desc: 汇聚所有并行节点的输出，生成最终交付结果
    integrations: 无
    """
    ctx = runtime.context
    
    # 直接汇聚各节点的输出
    return ResultSummaryOutput(
        strategy_report=state.strategy_report,
        seven_day_scripts=state.seven_day_scripts,
        compliance_report=state.compliance_report,
        plagiarism_report=state.plagiarism_report
    )