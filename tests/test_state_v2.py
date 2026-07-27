import pytest
from pydantic import ValidationError

from graphs.state_v2 import GraphInput


def base_input(mode: str) -> dict:
    return {
        "generation_mode": mode,
        "output_schema_version": 2,
        "questionnaire_content": '{"赛道":"个人成长"}',
    }


def test_weekly_plan_validates_date():
    payload = base_input("weekly_plan")
    payload["plan_start_date"] = "2026-08-01"
    assert GraphInput.model_validate(payload).plan_days == 7


def test_invalid_mode_is_rejected_instead_of_silently_routed():
    with pytest.raises(ValidationError, match="generation_mode"):
        GraphInput.model_validate(base_input("unknown"))


def test_daily_script_requires_complete_matching_plan():
    payload = base_input("daily_script")
    payload.update(
        {
            "target_date": "2026-08-01",
            "daily_plan": {
                "date": "2026-08-02",
                "theme": "主题",
                "objective": "目标",
                "content_type": "口播",
                "key_point": "要点",
            },
        }
    )
    with pytest.raises(ValidationError, match="daily_plan.date 必须与 target_date 一致"):
        GraphInput.model_validate(payload)


def test_adjust_script_accepts_explicit_current_script():
    payload = base_input("adjust_script")
    payload.update(
        {
            "adjustment_instruction": "改得更简洁",
            "current_script": {"title": "原题", "content": "原脚本"},
        }
    )
    result = GraphInput.model_validate(payload)
    assert result.current_script.title == "原题"


def test_unknown_fields_are_rejected():
    payload = base_input("weekly_plan")
    payload.update({"plan_start_date": "2026-08-01", "plan_start_data": "typo"})
    with pytest.raises(ValidationError, match="plan_start_data"):
        GraphInput.model_validate(payload)
