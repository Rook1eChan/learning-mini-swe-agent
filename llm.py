import os
import re
from pathlib import Path
import yaml
from pydantic import BaseModel
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

class BailianModelConfig(BaseModel):
    model_name: str
    base_url: str

def load_config(path: str) -> BailianModelConfig:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return BailianModelConfig(**data["model"])

class BailianModel:
    def __init__(
        self,
        config = load_config("config.yaml"),
        api_key: str = os.getenv("LLM_API_KEY"),
        tools: list[dict] = None,
        extra_body: dict = None,
        enable_thinking: bool = True,  # 部分模型支持
    ):
        if api_key is None:
            raise ValueError("请将LLM_API_KEY写入.env")

        self.config = config
        self.tools = tools
        self.extra_body = extra_body or {}
        self._client = OpenAI(
            api_key=api_key, 
            base_url=self.config.base_url
        )
        if re.match(r"qwen3\.[67]-", self.config.model_name):
            self.extra_body["enable_thinking"] = enable_thinking

    def chat(self, messages: list[dict]) -> dict:
        """调用一次LLM"""
        response = self._client.chat.completions.create(
            model=self.config.model_name,
            messages=messages,
            tools=self.tools,
            extra_body=self.extra_body,
        )

        data = response.model_dump()
        msg = data["choices"][0]["message"]
        finish_reason = data["choices"][0].get("finish_reason")
        usage = data.get("usage") or {}

        reasoning_tokens = (usage.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0
        output_tokens = (usage.get("completion_tokens") or 0) - reasoning_tokens
        cached_tokens = (usage.get("prompt_tokens_details") or {}).get("cached_tokens") or 0

        return {
            "message": msg.get("content") or "",
            "reasoning_content": msg.get("reasoning_content") or "",
            "tool_calls": msg.get("tool_calls"),
            "finish_reason": finish_reason,
            "cost": {
                "input_tokens": usage.get("prompt_tokens", 0),  # 输入
                "cached_tokens": cached_tokens,  # 命中
                "reasoning_tokens": reasoning_tokens,  # 推理
                "output_tokens": output_tokens,  # 回答
            } if usage else None,
        }


if __name__ == "__main__":
    pass