from logging import getLogger
import os
import time
import asyncio
from typing import Dict, List, Optional, Union
from pydantic import BaseModel, Field
import requests
import json

from agentverse.llms.base import LLMResult
from . import llm_registry
from .base import BaseChatModel, BaseCompletionModel, BaseModelArgs

logger = getLogger()

# 豆包API配置
DOUBAO_API_KEY = os.environ.get("DOUBAO_API_KEY")
DOUBAO_API_SECRET = os.environ.get("DOUBAO_API_SECRET")
DOUBAO_API_BASE = os.environ.get("DOUBAO_API_BASE", "https://ark.cn-beijing.volces.com/api/v3")

if not DOUBAO_API_KEY or not DOUBAO_API_SECRET:
    logger.info(
        "Doubao API keys are not set. Please set DOUBAO_API_KEY and DOUBAO_API_SECRET environment variables"
    )
    is_doubao_available = False
else:
    is_doubao_available = True


class DoubaoChatArgs(BaseModelArgs):
    model: str = Field(default="doubao-pro-1-5-250929")
    max_tokens: int = Field(default=2048)
    temperature: float = Field(default=1.0)
    top_p: float = Field(default=0.8)
    stop: Optional[Union[str, List]] = Field(default=None)
    presence_penalty: float = Field(default=0.0)
    frequency_penalty: float = Field(default=0.0)


class DoubaoCompletionArgs(DoubaoChatArgs):
    model: str = Field(default="doubao-pro-1-5-250929")


def generate_access_token(api_key: str, api_secret: str) -> str:
    """生成豆包API的访问令牌"""
    url = "https://ark.cn-beijing.volces.com/api/v3/auth"
    headers = {
        "Content-Type": "application/json",
    }
    data = {
        "api_key": api_key,
        "api_secret": api_secret
    }
    try:
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        return response.json()["result"]["access_token"]
    except Exception as e:
        logger.error(f"Failed to generate Doubao access token: {e}")
        raise


class DoubaoBase:
    """豆包API基类"""
    def __init__(self, api_key_list: list = None, **kwargs):
        self.api_key_list = api_key_list or []
        self.current_key_idx = 0
        self.access_tokens = {}

    def get_current_api_key(self):
        """获取当前API密钥对"""
        if not self.api_key_list:
            raise ValueError("No Doubao API keys configured")

        key_pair = self.api_key_list[self.current_key_idx]
        if isinstance(key_pair, str):
            # 假设是单个API密钥（可能需要调整）
            return key_pair, ""
        elif isinstance(key_pair, (list, tuple)) and len(key_pair) >= 2:
            return key_pair[0], key_pair[1]
        else:
            raise ValueError("Invalid Doubao API key format")

    def get_access_token(self):
        """获取访问令牌"""
        api_key, api_secret = self.get_current_api_key()
        if api_key not in self.access_tokens:
            self.access_tokens[api_key] = generate_access_token(api_key, api_secret)
        return self.access_tokens[api_key]

    def rotate_api_key(self):
        """轮换API密钥"""
        self.current_key_idx = (self.current_key_idx + 1) % len(self.api_key_list)


@llm_registry.register("doubao-chat")
@llm_registry.register("doubao-pro-1-5-250929")
class DoubaoChat(BaseChatModel):
    args: DoubaoChatArgs = Field(default_factory=DoubaoChatArgs)

    def __init__(self, max_retry: int = 3, **kwargs):
        args = DoubaoChatArgs()
        args = args.dict()

        for k, v in args.items():
            args[k] = kwargs.pop(k, v)

        super().__init__(args=args, max_retry=max_retry)
        self.doubao_base = DoubaoBase(kwargs.pop('api_key_list', []))

    def _construct_messages(self, prompts: list):
        messages = []
        for prompt in prompts:
            messages.append([
                {"role": "user", "content": prompt}
            ])
        return messages

    def generate_response(self, prompt: str) -> LLMResult:
        messages = self._construct_messages(prompt)

        for attempt in range(self.max_retry):
            try:
                access_token = self.doubao_base.get_access_token()

                url = f"{DOUBAO_API_BASE}/chat/completions"
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {access_token}"
                }

                data = {
                    "model": self.args.model,
                    "messages": messages[0],  # 只取第一个对话
                    "max_tokens": self.args.max_tokens,
                    "temperature": self.args.temperature,
                    "top_p": self.args.top_p,
                    "stream": False
                }

                if self.args.stop:
                    data["stop"] = self.args.stop

                response = requests.post(url, headers=headers, json=data)
                response.raise_for_status()
                response_json = response.json()

                if response_json.get("code") != 0:
                    raise Exception(f"Doubao API error: {response_json.get('message')}")

                result = response_json["result"]
                usage = result["usage"]

                return LLMResult(
                    content=result["choices"][0]["message"]["content"],
                    send_tokens=usage["prompt_tokens"],
                    recv_tokens=usage["completion_tokens"],
                    total_tokens=usage["total_tokens"],
                )

            except Exception as e:
                logger.error(f"Doubao API request failed (attempt {attempt + 1}/{self.max_retry}): {e}")

                if attempt < self.max_retry - 1:
                    # 轮换API密钥并重试
                    self.doubao_base.rotate_api_key()
                    time.sleep(2)
                else:
                    raise

        raise Exception("Max retries exceeded")

    async def agenerate_response(self, prompt: str) -> LLMResult:
        # 简化实现，实际应该使用异步HTTP客户端
        return self.generate_response(prompt)


@llm_registry.register("doubao-embedding")
class DoubaoEmbedding(BaseCompletionModel):
    args: DoubaoCompletionArgs = Field(default_factory=DoubaoCompletionArgs)

    def __init__(self, max_retry: int = 3, **kwargs):
        args = DoubaoCompletionArgs()
        args = args.dict()

        for k, v in args.items():
            args[k] = kwargs.pop(k, v)

        super().__init__(args=args, max_retry=max_retry)
        self.doubao_base = DoubaoBase(kwargs.pop('api_key_list', []))

    def generate_response(self, prompt: str) -> LLMResult:
        for attempt in range(self.max_retry):
            try:
                access_token = self.doubao_base.get_access_token()

                url = f"{DOUBAO_API_BASE}/embeddings"
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {access_token}"
                }

                data = {
                    "model": "text-embedding-v1",  # 豆包的embedding模型
                    "input": prompt
                }

                response = requests.post(url, headers=headers, json=data)
                response.raise_for_status()
                response_json = response.json()

                if response_json.get("code") != 0:
                    raise Exception(f"Doubao Embedding API error: {response_json.get('message')}")

                result = response_json["result"]

                return LLMResult(
                    content=result["data"][0]["embedding"],
                )

            except Exception as e:
                logger.error(f"Doubao Embedding API request failed (attempt {attempt + 1}/{self.max_retry}): {e}")

                if attempt < self.max_retry - 1:
                    self.doubao_base.rotate_api_key()
                    time.sleep(2)
                else:
                    raise

        raise Exception("Max retries exceeded")

    async def agenerate_response(self, sentences: str) -> LLMResult:
        # 简化实现
        results = []
        for sentence in sentences:
            results.append(self.generate_response(sentence))
        return results
