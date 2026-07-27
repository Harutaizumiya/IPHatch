"""
每日内容工作流 V2 - 状态定义
支持三种生成模式：weekly_plan / daily_script / adjust_script
"""
from typing import List, Optional, Dict, Any, Literal
from pydantic import BaseModel, Field


# ========== 全局状态 ==========
class GlobalState(BaseModel):
    """全局状态定义"""
    # 输入参数
    generation_mode: str = Field(..., description="生成模式：weekly_plan/daily_script/adjust_script")
    output_schema_version: int = Field(default=2, description="输出Schema版本，固定为2")
    questionnaire_content: str = Field(..., description="问卷答案JSON字符串")
    top_content_list: List[str] = Field(default=[], description="爆款参考列表，可为空")
    content_preferences: List[str] = Field(default=[], description="用户长期内容偏好，越靠后优先级越高")
    
    # 周计划专用
    plan_start_date: str = Field(default="", description="周计划开始日期 yyyy-MM-dd")
    plan_days: int = Field(default=7, description="计划天数，固定为7")
    
    # 每日脚本专用
    target_date: str = Field(default="", description="目标日期 yyyy-MM-dd")
    daily_plan: Dict[str, Any] = Field(default={}, description="当天计划 {date, theme, objective, content_type, key_point}")
    
    # 重写专用
    adjustment_instruction: str = Field(default="", description="用户调整指令")
    
    # 输出结果
    weekly_plan: List[Dict[str, Any]] = Field(default=[], description="周计划结果（仅weekly_plan模式）")
    daily_script: Dict[str, Any] = Field(default={}, description="每日脚本结果（daily_script/adjust_script模式）")


# ========== 图输入 ==========
class GraphInput(BaseModel):
    """工作流输入"""
    generation_mode: str = Field(..., description="生成模式：weekly_plan/daily_script/adjust_script")
    output_schema_version: int = Field(default=2, description="输出Schema版本，固定为2")
    questionnaire_content: str = Field(..., description="问卷答案JSON字符串")
    top_content_list: List[str] = Field(default=[], description="爆款参考列表，可为空")
    content_preferences: List[str] = Field(default=[], description="用户长期内容偏好")
    plan_start_date: str = Field(default="", description="周计划开始日期")
    plan_days: int = Field(default=7, description="计划天数")
    target_date: str = Field(default="", description="目标日期")
    daily_plan: Dict[str, Any] = Field(default={}, description="当天计划")
    adjustment_instruction: str = Field(default="", description="用户调整指令")


# ========== 图输出 ==========
class GraphOutput(BaseModel):
    """工作流输出"""
    weekly_plan: List[Dict[str, Any]] = Field(default=[], description="周计划结果")
    daily_script: Dict[str, Any] = Field(default={}, description="每日脚本结果")


# ========== 条件判断输入 ==========
class ModeRouterInput(BaseModel):
    """模式路由条件判断输入"""
    generation_mode: str = Field(..., description="生成模式")


# ========== 周计划节点 ==========
class WeeklyPlanNodeInput(BaseModel):
    """周计划节点输入"""
    questionnaire_content: str = Field(..., description="问卷内容")
    top_content_list: List[str] = Field(default=[], description="爆款参考")
    content_preferences: List[str] = Field(default=[], description="内容偏好")
    plan_start_date: str = Field(..., description="开始日期")
    plan_days: int = Field(default=7, description="计划天数")


class WeeklyPlanNodeOutput(BaseModel):
    """周计划节点输出"""
    weekly_plan: List[Dict[str, Any]] = Field(..., description="7天主题规划")


# ========== 每日脚本节点 ==========
class DailyScriptNodeInput(BaseModel):
    """每日脚本节点输入"""
    questionnaire_content: str = Field(..., description="问卷内容")
    top_content_list: List[str] = Field(default=[], description="爆款参考")
    content_preferences: List[str] = Field(default=[], description="内容偏好")
    target_date: str = Field(..., description="目标日期")
    daily_plan: Dict[str, Any] = Field(..., description="当天计划")


class DailyScriptNodeOutput(BaseModel):
    """每日脚本节点输出"""
    daily_script: Dict[str, Any] = Field(..., description="完整脚本 {title, content}")


# ========== 重写脚本节点 ==========
class AdjustScriptNodeInput(BaseModel):
    """重写脚本节点输入"""
    questionnaire_content: str = Field(..., description="问卷内容（含当前文案和调整指令）")
    top_content_list: List[str] = Field(default=[], description="爆款参考")
    content_preferences: List[str] = Field(default=[], description="内容偏好")
    adjustment_instruction: str = Field(..., description="用户调整指令")


class AdjustScriptNodeOutput(BaseModel):
    """重写脚本节点输出"""
    daily_script: Dict[str, Any] = Field(..., description="重写后的脚本 {title, content}")
