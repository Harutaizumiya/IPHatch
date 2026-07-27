"""每日内容工作流 V2 的输入、输出和节点状态定义。"""
from datetime import date
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


GenerationMode = Literal["weekly_plan", "daily_script", "adjust_script"]


class StrictModel(BaseModel):
    """拒绝拼错的字段，避免调用方以为参数已经生效。"""

    model_config = ConfigDict(extra="forbid")


class WeeklyPlanItem(StrictModel):
    date: str
    theme: str = Field(min_length=1, max_length=200)
    objective: str = Field(min_length=1, max_length=500)
    content_type: str = Field(min_length=1, max_length=50)
    key_point: str = Field(min_length=1, max_length=1000)

    @field_validator("date")
    @classmethod
    def validate_date(cls, value: str) -> str:
        _parse_iso_date(value, "weekly_plan.date")
        return value


class DailyScript(StrictModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1)


def _parse_iso_date(value: str, field_name: str) -> None:
    try:
        date.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} 必须是有效的 yyyy-MM-dd 日期") from exc


# ========== 全局状态 ==========
class GlobalState(BaseModel):
    """全局状态定义"""
    # 输入参数
    generation_mode: GenerationMode = Field(..., description="生成模式")
    output_schema_version: Literal[2] = Field(default=2, description="输出Schema版本")
    questionnaire_content: str = Field(..., description="问卷答案JSON字符串")
    top_content_list: List[str] = Field(default_factory=list, description="爆款参考列表，可为空")
    content_preferences: List[str] = Field(default_factory=list, description="用户长期内容偏好，越靠后优先级越高")
    
    # 周计划专用
    plan_start_date: str = Field(default="", description="周计划开始日期 yyyy-MM-dd")
    plan_days: int = Field(default=7, description="计划天数，固定为7")
    
    # 每日脚本专用
    target_date: str = Field(default="", description="目标日期 yyyy-MM-dd")
    daily_plan: Dict[str, Any] = Field(default_factory=dict, description="当天计划")
    
    # 重写专用
    adjustment_instruction: str = Field(default="", description="用户调整指令")
    current_script: Optional[DailyScript] = Field(default=None, description="当前脚本；旧调用可继续将其放入问卷文本")
    
    # 输出结果
    weekly_plan: List[WeeklyPlanItem] = Field(default_factory=list, description="周计划结果")
    daily_script: Optional[DailyScript] = Field(default=None, description="每日脚本结果")


# ========== 图输入 ==========
class GraphInput(StrictModel):
    """工作流输入"""
    generation_mode: GenerationMode = Field(..., description="生成模式")
    output_schema_version: Literal[2] = Field(default=2, description="输出Schema版本")
    questionnaire_content: str = Field(min_length=1, description="问卷答案JSON字符串")
    top_content_list: List[str] = Field(default_factory=list, description="爆款参考列表，可为空")
    content_preferences: List[str] = Field(default_factory=list, description="用户长期内容偏好")
    plan_start_date: str = Field(default="", description="周计划开始日期")
    plan_days: int = Field(default=7, ge=1, le=30, description="计划天数")
    target_date: str = Field(default="", description="目标日期")
    daily_plan: Dict[str, Any] = Field(default_factory=dict, description="当天计划")
    adjustment_instruction: str = Field(default="", description="用户调整指令")
    current_script: Optional[DailyScript] = Field(default=None, description="待重写脚本")

    @model_validator(mode="after")
    def validate_mode_inputs(self) -> "GraphInput":
        if self.generation_mode == "weekly_plan":
            _parse_iso_date(self.plan_start_date, "plan_start_date")
        elif self.generation_mode == "daily_script":
            _parse_iso_date(self.target_date, "target_date")
            required = {"date", "theme", "objective", "content_type", "key_point"}
            missing = sorted(required - self.daily_plan.keys())
            if missing:
                raise ValueError(f"daily_plan 缺少字段: {', '.join(missing)}")
            _parse_iso_date(str(self.daily_plan["date"]), "daily_plan.date")
            if self.daily_plan["date"] != self.target_date:
                raise ValueError("daily_plan.date 必须与 target_date 一致")
        elif not self.adjustment_instruction.strip():
            raise ValueError("adjust_script 模式必须提供 adjustment_instruction")
        return self


# ========== 图输出 ==========
class GraphOutput(BaseModel):
    """工作流输出"""
    weekly_plan: List[WeeklyPlanItem] = Field(default_factory=list, description="周计划结果")
    daily_script: Optional[DailyScript] = Field(default=None, description="每日脚本结果")


# ========== 条件判断输入 ==========
class ModeRouterInput(BaseModel):
    """模式路由条件判断输入"""
    generation_mode: GenerationMode = Field(..., description="生成模式")


# ========== 周计划节点 ==========
class WeeklyPlanNodeInput(BaseModel):
    """周计划节点输入"""
    questionnaire_content: str = Field(..., description="问卷内容")
    top_content_list: List[str] = Field(default_factory=list, description="爆款参考")
    content_preferences: List[str] = Field(default_factory=list, description="内容偏好")
    plan_start_date: str = Field(..., description="开始日期")
    plan_days: int = Field(default=7, description="计划天数")


class WeeklyPlanNodeOutput(BaseModel):
    """周计划节点输出"""
    weekly_plan: List[WeeklyPlanItem] = Field(..., description="多天主题规划")


# ========== 每日脚本节点 ==========
class DailyScriptNodeInput(BaseModel):
    """每日脚本节点输入"""
    questionnaire_content: str = Field(..., description="问卷内容")
    top_content_list: List[str] = Field(default_factory=list, description="爆款参考")
    content_preferences: List[str] = Field(default_factory=list, description="内容偏好")
    target_date: str = Field(..., description="目标日期")
    daily_plan: Dict[str, Any] = Field(..., description="当天计划")


class DailyScriptNodeOutput(BaseModel):
    """每日脚本节点输出"""
    daily_script: DailyScript = Field(..., description="完整脚本")


# ========== 重写脚本节点 ==========
class AdjustScriptNodeInput(BaseModel):
    """重写脚本节点输入"""
    questionnaire_content: str = Field(..., description="问卷内容")
    top_content_list: List[str] = Field(default_factory=list, description="爆款参考")
    content_preferences: List[str] = Field(default_factory=list, description="内容偏好")
    adjustment_instruction: str = Field(..., description="用户调整指令")
    current_script: Optional[DailyScript] = Field(default=None, description="待重写脚本")


class AdjustScriptNodeOutput(BaseModel):
    """重写脚本节点输出"""
    daily_script: DailyScript = Field(..., description="重写后的脚本")
