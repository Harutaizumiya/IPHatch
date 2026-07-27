"""
通用 LLM 客户端包装类
支持无缝对接 DeepSeek API (使用 deepseek-v4) 及标准 OpenAI 协议
若未配置 DEEPSEEK_API_KEY / OPENAI_API_KEY，则自动回退至 Coze 开发 SDK 客户端
"""
import os
from typing import Any, List, Optional
from dotenv import load_dotenv
from langchain_core.runnables import RunnableConfig
from langchain_openai import ChatOpenAI
from coze_coding_dev_sdk import LLMClient as CozeLLMClient

# 自动加载根目录的 .env 文件
load_dotenv()


class DeepSeekClientAdapter:
    """
    DeepSeek API 适配器，接口与 Coze LLMClient 保持一致
    """
    def __init__(self, api_key: str, base_url: str = "https://api.deepseek.com", default_model: str = "deepseek-v4"):
        self.api_key = api_key
        self.base_url = base_url
        self.default_model = default_model

    def invoke(
        self,
        messages: List[Any],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_completion_tokens: int = 4000,
        config: Optional[RunnableConfig] = None,
    ) -> Any:
        # 优先读取环境变量 DEEPSEEK_MODEL
        env_model = os.getenv("DEEPSEEK_MODEL")
        if env_model:
            target_model = env_model
        elif model and model not in ["doubao-seed-1-8-251228"]:
            target_model = model
        else:
            target_model = self.default_model

        llm = ChatOpenAI(
            model=target_model,
            openai_api_key=self.api_key,
            openai_api_base=self.base_url,
            temperature=temperature,
            max_tokens=max_completion_tokens,
            # 必须开启 streaming，on_llm_new_token 才会逐 token 触发；
            # 否则 LangGraph stream_mode="messages" 拿不到文本 delta（见迁移计划 D9）
            streaming=True,
        )
        # 透传 RunnableConfig，使 LangGraph 的 stream_mode="messages" token 回调能触发
        return llm.invoke(messages, config=config) if config is not None else llm.invoke(messages)


def get_llm_client(ctx=None, default_model: str = "deepseek-v4") -> Any:
    """
    工厂函数：自动检测环境变量并返回匹配的 LLM 客户端
    """
    api_key = os.getenv("DEEPSEEK_API_KEY") or os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    
    if api_key:
        model = os.getenv("DEEPSEEK_MODEL", default_model)
        return DeepSeekClientAdapter(api_key=api_key, base_url=base_url, default_model=model)
    else:
        # 回退至原原生 Coze 开发 SDK 客户端
        return CozeLLMClient(ctx=ctx)
