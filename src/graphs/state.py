from typing import Dict, List, Optional
from pydantic import BaseModel, Field


# ==================== 全局状态定义 ====================
class GlobalState(BaseModel):
    """工作流全局状态"""
    questionnaire_content: str = Field(default="", description="问卷原始内容")
    top_content_list: List[str] = Field(default=[], description="10篇爆款文案列表")
    parsed_data: Dict = Field(default={}, description="解析后的问卷数据")
    content_analysis: Dict = Field(default={}, description="爆款文案分析结果")
    strategy_report: str = Field(default="", description="九大板块策略报告")
    seven_day_scripts: List[str] = Field(default=[], description="七天脚本列表")
    compliance_report: str = Field(default="", description="合规检查报告")
    plagiarism_report: str = Field(default="", description="查重清零报告")
    final_scripts: List[str] = Field(default=[], description="最终交付脚本")


# ==================== 图输入输出定义 ====================
class GraphInput(BaseModel):
    """工作流输入：问卷 + 爆款文案（可选）"""
    questionnaire_content: str = Field(..., description="IP孵化诊断问卷内容（15个字段）")
    top_content_list: List[str] = Field(default=[], description="客户提供的想仿制的爆款文案列表（可选，0-10篇，不强制要求）")


class GraphOutput(BaseModel):
    """工作流输出：完整IP孵化方案"""
    strategy_report: str = Field(..., description="九大板块策略报告")
    seven_day_scripts: List[str] = Field(..., description="七天内容脚本")
    compliance_report: str = Field(..., description="合规检查报告")
    plagiarism_report: str = Field(..., description="查重清零报告")


# ==================== 节点输入输出定义 ====================
# 1. 问卷解析节点
class QuestionnaireParseInput(BaseModel):
    """问卷解析节点输入"""
    questionnaire_content: str = Field(..., description="问卷原始内容")


class QuestionnaireParseOutput(BaseModel):
    """问卷解析节点输出"""
    parsed_data: Dict = Field(..., description="解析后的结构化数据（15个字段）")


# 2. 爆款文案分析节点
class ContentAnalysisInput(BaseModel):
    """爆款文案分析节点输入"""
    top_content_list: List[str] = Field(..., description="10篇爆款文案列表")


class ContentAnalysisOutput(BaseModel):
    """爆款文案分析节点输出"""
    content_analysis: Dict = Field(..., description="爆款分析结果（6维度+S/A/B权重）")


# 3. 策略报告生成节点
class StrategyReportInput(BaseModel):
    """策略报告生成节点输入"""
    parsed_data: Dict = Field(..., description="问卷解析数据")
    content_analysis: Dict = Field(..., description="爆款分析结果")


class StrategyReportOutput(BaseModel):
    """策略报告生成节点输出"""
    strategy_report: str = Field(..., description="九大板块策略报告")


# 4. 七天脚本生成节点
class ScriptGenerationInput(BaseModel):
    """七天脚本生成节点输入"""
    strategy_report: str = Field(..., description="策略报告")
    content_analysis: Dict = Field(..., description="爆款分析结果（用于权重排位）")


class ScriptGenerationOutput(BaseModel):
    """七天脚本生成节点输出"""
    seven_day_scripts: List[str] = Field(default=[], description="七天脚本列表")


# 5. 合规自检节点
class ComplianceCheckInput(BaseModel):
    """合规自检节点输入"""
    seven_day_scripts: List[str] = Field(..., description="七天脚本列表")


class ComplianceCheckOutput(BaseModel):
    """合规自检节点输出"""
    compliance_report: str = Field(..., description="合规检查报告")
    passed_scripts: List[str] = Field(default=[], description="合规通过的脚本")


# 6. 查重清零节点
class PlagiarismCheckInput(BaseModel):
    """查重清零节点输入"""
    passed_scripts: List[str] = Field(..., description="合规通过的脚本")
    top_content_list: List[str] = Field(..., description="原始10篇爆款文案")


class PlagiarismCheckOutput(BaseModel):
    """查重清零节点输出"""
    plagiarism_report: str = Field(..., description="查重清零报告")
    final_scripts: List[str] = Field(default=[], description="最终交付脚本（查重清零）")


# 7. 结果汇总节点
class ResultSummaryInput(BaseModel):
    """结果汇总节点输入"""
    strategy_report: str = Field(..., description="策略报告")
    seven_day_scripts: List[str] = Field(..., description="七天脚本")
    compliance_report: str = Field(..., description="合规检查报告")
    plagiarism_report: str = Field(..., description="查重清零报告")


class ResultSummaryOutput(BaseModel):
    """结果汇总节点输出（等同于GraphOutput）"""
    strategy_report: str = Field(..., description="九大板块策略报告")
    seven_day_scripts: List[str] = Field(..., description="七天内容脚本")
    compliance_report: str = Field(..., description="合规检查报告")
    plagiarism_report: str = Field(..., description="查重清零报告")