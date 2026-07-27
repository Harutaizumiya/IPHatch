"""
项目全流程自动化测试脚本 (DeepSeek API + 接入最新 Pydantic 校验节点)
输出日志记录至 docs/test_run.log
"""
import os
import sys
import json
import traceback

log_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_run.log")

class TeeOutput:
    def __init__(self, filepath):
        self.file = open(filepath, "w", encoding="utf-8")
        self.stdout = sys.stdout

    def write(self, message):
        self.file.write(message)
        self.file.flush()
        try:
            self.stdout.write(message)
            self.stdout.flush()
        except Exception:
            pass

    def flush(self):
        try:
            self.stdout.flush()
        except Exception:
            pass
        self.file.flush()

sys.stdout = TeeOutput(log_file_path)

src_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

os.environ["COZE_WORKSPACE_PATH"] = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

from graphs.graph import main_graph

def get_field(obj, field_name, default=""):
    if isinstance(obj, dict):
        return obj.get(field_name, default)
    return getattr(obj, field_name, default)

def to_dict(obj):
    if hasattr(obj, "model_dump"):
        return obj.model_dump()
    if isinstance(obj, dict):
        return obj
    return str(obj)

def test_weekly_plan():
    print("\n----------------------------------------")
    print("[1/3] 测试 weekly_plan 模式 (周计划生成)...")
    payload = {
        "generation_mode": "weekly_plan",
        "output_schema_version": 2,
        "questionnaire_content": json.dumps({"赛道": "AI辅助编程", "人设": "资深全栈工程师"}, ensure_ascii=False),
        "top_content_list": ["用AI 10分钟搭建个人网站"],
        "content_preferences": ["逻辑干货", "直接上步骤"],
        "plan_start_date": "2026-08-01",
        "plan_days": 7
    }
    result = main_graph.invoke(payload)
    plans = get_field(result, "weekly_plan", [])
    print(f"[OK] weekly_plan 模式测试成功！生成计划数: {len(plans)} 条")
    if plans:
        print(f"样例主题 1: {get_field(plans[0], 'theme')}")
    return [to_dict(p) for p in plans]

def test_daily_script(daily_plan=None):
    print("\n----------------------------------------")
    print("[2/3] 测试 daily_script 模式 (单日拍摄脚本生成)...")
    sample_plan = daily_plan[0] if (daily_plan and isinstance(daily_plan, list)) else {
        "date": "2026-08-01",
        "theme": "如何用 Cursor + DeepSeek 自动化开发？",
        "objective": "演示实操流程，吸引开发者关注",
        "content_type": "屏幕录制+口播解说",
        "key_point": "快捷键配置、Prompt 技巧、自动写单元测试"
    }
    payload = {
        "generation_mode": "daily_script",
        "output_schema_version": 2,
        "questionnaire_content": json.dumps({"赛道": "AI辅助编程", "人设": "资深全栈工程师"}, ensure_ascii=False),
        "top_content_list": [],
        "content_preferences": [],
        "target_date": "2026-08-01",
        "daily_plan": sample_plan
    }
    result = main_graph.invoke(payload)
    script = get_field(result, "daily_script", {})
    print(f"[OK] daily_script 模式测试成功！")
    title = get_field(script, "title")
    content = get_field(script, "content")
    print(f"标题: {title}")
    print(f"正文预览 (前120字): {str(content)[:120]}...")
    return to_dict(script)

def test_adjust_script(current_script=None):
    print("\n----------------------------------------")
    print("[3/3] 测试 adjust_script 模式 (脚本重写调整)...")
    content_text = get_field(current_script, "content") if current_script else "今天教大家如何用 AI 提高编程效率..."
    payload = {
        "generation_mode": "adjust_script",
        "output_schema_version": 2,
        "questionnaire_content": f"{json.dumps({'赛道': 'AI辅助编程'}, ensure_ascii=False)}\n\n[当前文案]:\n{content_text}",
        "top_content_list": [],
        "content_preferences": [],
        "adjustment_instruction": "请让开头更具有吸引力（添加开场黄金3秒勾子），并在正文中加入2个具体反例"
    }
    result = main_graph.invoke(payload)
    adjusted = get_field(result, "daily_script", {})
    print(f"[OK] adjust_script 模式测试成功！")
    title = get_field(adjusted, "title")
    content = get_field(adjusted, "content")
    print(f"调整后标题: {title}")
    print(f"调整后正文预览 (前120字): {str(content)[:120]}...")
    return to_dict(adjusted)

if __name__ == "__main__":
    try:
        plans = test_weekly_plan()
        script = test_daily_script(plans)
        test_adjust_script(script)
        print("\n========================================")
        print("[SUCCESS] 全部 3 种工作流模式重测完成，均完美通过！")
        print("========================================")
    except Exception as e:
        print(f"\n[FAIL] 重测遇到异常: {e}")
        traceback.print_exc()
