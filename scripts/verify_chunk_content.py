"""确认 streaming=True 时 ChatOpenAI.stream 的 chunk.content 是否有实际中文内容。

LangGraph stream_mode="messages" 拿的是 AIMessageChunk.content,不是 callback token 参数。
若 chunk.content 全空,则 messages mode 也拿不到可展示的 delta。
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI

load_dotenv()

client = ChatOpenAI(
    model=os.getenv("DEEPSEEK_MODEL", "deepseek-v4-flash"),
    openai_api_key=os.getenv("DEEPSEEK_API_KEY"),
    openai_api_base=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
    temperature=0.7,
    max_tokens=30,
    streaming=True,
)

print("=== stream() 的 chunk.content ===")
all_content = []
empty_count = 0
non_empty_samples = []
for i, chunk in enumerate(client.stream([HumanMessage(content="用中文说一句话")])):
    c = chunk.content
    if isinstance(c, str):
        if c == "":
            empty_count += 1
        else:
            non_empty_samples.append(c)
        all_content.append(c)
    else:
        # 可能是 list of blocks
        non_empty_samples.append(repr(c))

print(f"总 chunk 数: {len(all_content)}")
print(f"空 content: {empty_count}")
print(f"非空 samples: {non_empty_samples[:8]}")
print(f"拼接结果: {''.join(all_content)!r}")
