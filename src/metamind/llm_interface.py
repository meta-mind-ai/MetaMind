from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, List
import openai
import logging

logger = logging.getLogger(__name__)


class BaseLLM(ABC):
    def __init__(self, config: Dict[str, Any]):
        self.config = config

    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> str:
        pass


class OpenAILLM(BaseLLM):
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        if not self.config.get("api_key"):
            raise ValueError("OpenAI API key not found in config.")
        openai.api_key = self.config["api_key"]
        if hasattr(openai, "OpenAI"):
            self.client = openai.OpenAI(
                api_key=self.config["api_key"],
                base_url=self.config.get("base_url", "https://api.openai.com/v1"),
            )
        else:
            openai.api_base = self.config.get("base_url", "https://api.openai.com/v1")
            self.client = None
        self.model_name = self.config.get("model_name", "gpt-3.5-turbo")
        self.default_max_tokens = self.config.get("max_tokens", 1024)
        self.default_temperature = self.config.get("temperature", 0.7)

    def generate(self, prompt: str, **kwargs) -> str:
        max_tokens = kwargs.get("max_tokens", self.default_max_tokens)
        temperature = kwargs.get("temperature", self.default_temperature)
        try:
            if self.client:
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=temperature,
                    max_tokens=max_tokens,
                    **{
                        k: v
                        for k, v in kwargs.items()
                        if k not in ["max_tokens", "temperature"]
                    },
                )
                return response.choices[0].message.content.strip()
            else:
                response = openai.ChatCompletion.create(
                    model=self.model_name,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=temperature,
                    max_tokens=max_tokens,
                    **{
                        k: v
                        for k, v in kwargs.items()
                        if k not in ["max_tokens", "temperature"]
                    },
                )
                return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"[OpenAILLM] Error during API call: {e}")
            return f"Error generating response: {e}"

    def generate_response(
        self, prompt: str, system_prompt: Optional[str] = None, **kwargs
    ) -> str:
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            generation_params = {
                "model": self.model_name,
                "messages": messages,
                "temperature": kwargs.get("temperature", self.default_temperature),
                "max_tokens": kwargs.get("max_tokens", self.default_max_tokens),
            }
            if self.client:
                response = self.client.chat.completions.create(**generation_params)
                return response.choices[0].message.content.strip()
            else:
                response = openai.ChatCompletion.create(**generation_params)
                return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return f"抱歉，生成回复时出现错误: {str(e)}"

    def generate_structured_response(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        response_format: Optional[str] = None,
        **kwargs,
    ) -> str:
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            generation_params = {
                "model": self.model_name,
                "messages": messages,
                "temperature": kwargs.get("temperature", self.default_temperature),
                "max_tokens": kwargs.get("max_tokens", self.default_max_tokens),
            }
            if self.client and response_format == "json":
                generation_params["response_format"] = {"type": "json_object"}
            elif not self.client and response_format == "json":
                if system_prompt:
                    messages[0]["content"] += "\n请以JSON格式回复。"
                else:
                    messages.insert(
                        0, {"role": "system", "content": "请以JSON格式回复。"}
                    )
            if self.client:
                response = self.client.chat.completions.create(**generation_params)
            else:
                response = openai.ChatCompletion.create(**generation_params)
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Error generating structured response: {e}")
            return f"抱歉，生成结构化回复时出现错误: {str(e)}"

    def chat_completion(self, messages: List[Dict[str, str]], **kwargs) -> str:
        try:
            generation_params = {
                "model": self.model_name,
                "messages": messages,
                "temperature": kwargs.get("temperature", self.default_temperature),
                "max_tokens": kwargs.get("max_tokens", self.default_max_tokens),
            }
            if self.client:
                response = self.client.chat.completions.create(**generation_params)
            else:
                response = openai.ChatCompletion.create(**generation_params)
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Error in chat completion: {e}")
            return f"抱歉，聊天补全时出现错误: {str(e)}"
