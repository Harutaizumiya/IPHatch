"""
测试 DeepSeek API 适配器与节点代码导入
"""
import os
import sys

# 将 src 加入 sys.path
src_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

from utils.llm import get_llm_client

def test_llm_client_instantiation():
    # 测试未配置 key 时回退或配置 key 时实例化 Adapter
    os.environ["DEEPSEEK_API_KEY"] = "test_key_for_verification"
    client = get_llm_client()
    print(f"[SUCCESS] 客户端实例化成功: {type(client).__name__}, 默认模型: {client.default_model}")

if __name__ == "__main__":
    test_llm_client_instantiation()
