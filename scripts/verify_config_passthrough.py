"""验证 4.5.1 config 透传后 LLM token 回调能否触发。

核心假设:DeepSeekClientAdapter.invoke(messages, config=...) 时,config 上的
callback 会被 ChatOpenAI 触发(on_llm_new_token)。若不触发,LangGraph
stream_mode="messages" 拿不到 token,4.5.2 无意义。

分别测:streaming=False(默认) vs streaming=True。
"""
import os
import sys
from pathlib import Path

# 让 src 可导入
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from dotenv import load_dotenv
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig
from langchain_openai import ChatOpenAI

load_dotenv()


class TokenCollector(BaseCallbackHandler):
    def __init__(self):
        self.tokens = []

    def on_llm_new_token(self, token, **kwargs):
        self.tokens.append(token)


def run_case(streaming: bool):
    print(f"\n=== streaming={streaming} ===")
    client = ChatOpenAI(
        model=os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash"),
        openai_api_key=os.getenv("DEEPSEEK_API_KEY"),
        openai_api_base=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
        temperature=0.7,
        max_tokens=20,
        streaming=streaming,
    )
    collector = TokenCollector()
    config = RunnableConfig(callbacks=[collector])
    resp = client.invoke([HumanMessage(content="用中文说一句话")], config=config)
    print(f"response: {resp.content!r}")
    print(f"tokens collected: {len(collector.tokens)}")
    if collector.tokens:
        print(f"token samples: {collector.tokens[:5]}")
    return len(collector.tokens)


if __name__ == "__main__":
    n_default = run_case(streaming=False)
    n_stream = run_case(streaming=True)
    print("\n=== 结论 ===")
    if n_default > 0:
        print(f"✅ 默认 streaming=False 即可触发 token 回调({n_default} tokens) — config 透传足够")
    elif n_stream > 0:
        print(f"⚠️ 默认不触发,需 streaming=True 才能触发({n_stream} tokens) — 4.5.1 须加 streaming=True")
    else:
        print("❌ 两种都拿不到 token — config 透传方案不可行,需另想招")
