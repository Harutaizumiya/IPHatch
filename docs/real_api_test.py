"""
测试真实 DeepSeek API 连通性与生成效果，并将结果写入 test_result.json
"""
import os
import sys
import json

# 设置控制台输出编码为 utf-8
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# 设置项目源码路径
src_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

os.environ["COZE_WORKSPACE_PATH"] = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

from graphs.graph import main_graph

def run_test():
    result_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_result.json")
    try:
        result = main_graph.invoke({
            "generation_mode": "weekly_plan",
            "output_schema_version": 2,
            "questionnaire_content": json.dumps({"赛道": "个人成长", "人设": "高效能教练", "目标受众": "年轻职场人"}, ensure_ascii=False),
            "top_content_list": ["3个打破拖延的底层逻辑"],
            "content_preferences": ["逻辑清晰", "幽默接地气"],
            "plan_start_date": "2026-08-01",
            "plan_days": 3
        })
        
        output_data = {
            "status": "success",
            "model_used": os.getenv("DEEPSEEK_MODEL"),
            "weekly_plan": result.get("weekly_plan", [])
        }
        with open(result_path, "w", encoding="utf-8") as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        print("SUCCESS_FLAG")
    except Exception as e:
        output_data = {
            "status": "error",
            "error_msg": str(e)
        }
        with open(result_path, "w", encoding="utf-8") as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        print("ERROR_FLAG")

if __name__ == "__main__":
    run_test()
