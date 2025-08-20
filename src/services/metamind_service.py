import logging
import os
from typing import Dict, List, Any, Optional
from metamind import MetamindApplication

logger = logging.getLogger(__name__)


class MetamindService:
    def __init__(self):
        self.metamind_app = None
        self.is_initialized = False
        self._init_metamind()

    def _init_metamind(self):
        try:
            env_api_key = os.getenv("OPENAI_API_KEY")
            env_base_url = os.getenv("OPENAI_BASE_URL")
            if not env_api_key or env_api_key in ["your-openai-key", ""]:
                logger.info("环境变量中没有API密钥，尝试使用config.py中的配置...")
                try:
                    from metamind.config import LLM_CONFIG

                    if LLM_CONFIG.get("api_key") and LLM_CONFIG["api_key"] not in [
                        "your-openai-key",
                        "",
                    ]:
                        logger.info("使用config.py中的API密钥配置")
                        self.metamind_app = MetamindApplication()
                        self.is_initialized = True
                        logger.info("MetaMind服务初始化成功（使用config.py配置）")
                        return
                    else:
                        logger.warning("config.py中的API密钥也无效，使用回退模式")
                except ImportError as e:
                    logger.error(f"无法导入config.py: {e}")
                logger.warning("API密钥未正确配置，使用回退模式")
                self.metamind_app = None
                self.is_initialized = False
                return
            custom_config = {
                "llm_config": {
                    "api_key": env_api_key,
                    "base_url": env_base_url or "https://api.openai.com/v1",
                    "model_name": os.getenv("OPENAI_MODEL", "gpt-4o"),
                    "temperature": float(os.getenv("OPENAI_TEMPERATURE", "0.7")),
                    "max_tokens": int(os.getenv("OPENAI_MAX_TOKENS", "1000")),
                }
            }
            self.metamind_app = MetamindApplication(custom_config)
            self.is_initialized = True
            logger.info("MetaMind服务初始化成功（使用环境变量配置）")
        except Exception as e:
            logger.error(f"MetaMind初始化失败: {e}")
            self.metamind_app = None
            self.is_initialized = False

    def process_message(
        self,
        user_message: str,
        conversation_context: List[str],
        user_id: str = None,
        scene_id: int = None,
    ) -> Dict[str, Any]:
        if not self.is_initialized or not self.metamind_app:
            return self._fallback_response(user_message, conversation_context)
        try:
            memory_user_id = (
                f"user_{user_id}_scene_{scene_id}"
                if user_id and scene_id
                else f"user_{user_id}" if user_id else "default_user"
            )
            result = self.metamind_app.process_user_input(
                user_utterance=user_message,
                conversation_context=conversation_context,
                user_id=memory_user_id,
            )
            return {
                "success": True,
                "response": result.get("final_response", "抱歉，我现在无法回复。"),
                "metamind_details": {
                    "tom_hypotheses": result.get("tom_agent_hypotheses", []),
                    "selected_hypothesis": result.get(
                        "domain_agent_selected_hypothesis"
                    ),
                    "response_details": result.get("response_agent_details"),
                    "memory_summary": result.get("social_memory_updated_summary"),
                    "error_message": result.get("error_message"),
                },
                "processing_time": result.get("processing_time"),
                "user_id": memory_user_id,
            }
        except Exception as e:
            logger.error(f"MetaMind处理消息时出错: {e}")
            return self._fallback_response(
                user_message, conversation_context, error=str(e)
            )

    def _fallback_response(
        self, user_message: str, conversation_context: List[str], error: str = None
    ) -> Dict[str, Any]:
        simple_responses = {
            "你好": "您好！很高兴与您聊天。",
            "谢谢": "不客气！有什么其他需要帮助的吗？",
            "再见": "再见！期待下次与您聊天。",
            "帮助": "我是您的AI助手，可以回答问题和进行对话。请告诉我您需要什么帮助。",
        }
        user_message_lower = user_message.lower().strip()
        for keyword, response in simple_responses.items():
            if keyword in user_message_lower:
                return {
                    "success": True,
                    "response": response,
                    "metamind_details": None,
                    "fallback": True,
                    "error": error,
                }
        fallback_response = f"感谢您的消息：「{user_message}」。我会尽力帮助您，不过目前的AI功能还在完善中。您能否提供更多详细信息？"
        return {
            "success": True,
            "response": fallback_response,
            "metamind_details": None,
            "fallback": True,
            "error": error,
        }

    def get_user_memory_summary(
        self, user_id: str, scene_id: int = None
    ) -> Dict[str, Any]:
        if not self.is_initialized or not self.metamind_app:
            return {"summary": "记忆功能暂不可用", "available": False}
        try:
            memory_user_id = (
                f"user_{user_id}_scene_{scene_id}" if scene_id else f"user_{user_id}"
            )
            summary = self.metamind_app.get_user_memory_summary(memory_user_id)
            summary["available"] = True
            return summary
        except Exception as e:
            logger.error(f"获取用户记忆摘要失败: {e}")
            return {"summary": f"获取记忆摘要失败: {str(e)}", "available": False}

    def clear_user_memory(self, user_id: str, scene_id: int = None) -> bool:
        if not self.is_initialized or not self.metamind_app:
            return False
        try:
            memory_user_id = (
                f"user_{user_id}_scene_{scene_id}" if scene_id else f"user_{user_id}"
            )
            self.metamind_app.clear_user_memory(memory_user_id)
            return True
        except Exception as e:
            logger.error(f"清除用户记忆失败: {e}")
            return False

    def health_check(self) -> Dict[str, Any]:
        return {
            "metamind_initialized": self.is_initialized,
            "metamind_available": self.metamind_app is not None,
            "api_key_configured": bool(
                os.getenv("OPENAI_API_KEY")
                and os.getenv("OPENAI_API_KEY") not in ["your-openai-key", ""]
            ),
        }

    def update_config(self, new_config: Dict[str, Any]) -> bool:
        if not self.is_initialized or not self.metamind_app:
            return False
        try:
            self.metamind_app.update_config(new_config)
            return True
        except Exception as e:
            logger.error(f"更新配置失败: {e}")
            return False


metamind_service = MetamindService()
