import logging
import json
import re
from typing import Optional, Dict, Any


def setup_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(level)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    return logger


def parse_json_from_string(text: str) -> Optional[Dict[str, Any]]:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    json_patterns = [
        r"```json\s*(\{.*?\})\s*```",
        r"```\s*(\{.*?\})\s*```",
        r"(\{[^{}]*\})",
        r"(\[.*?\])",
    ]
    for pattern in json_patterns:
        matches = re.findall(pattern, text, re.DOTALL)
        for match in matches:
            try:
                return json.loads(match.strip())
            except json.JSONDecodeError:
                continue
    return None


def format_conversation_context(messages: list) -> str:
    if not messages:
        return ""
    formatted_messages = []
    for msg in messages:
        if isinstance(msg, str):
            formatted_messages.append(msg)
        elif hasattr(msg, "content") and hasattr(msg, "sender_type"):
            sender = "用户" if msg.sender_type == "user" else "AI"
            formatted_messages.append(f"{sender}: {msg.content}")
        else:
            formatted_messages.append(str(msg))
    return "\n".join(formatted_messages)


def truncate_text(text: str, max_length: int = 100) -> str:
    if len(text) <= max_length:
        return text
    return text[: max_length - 3] + "..."
