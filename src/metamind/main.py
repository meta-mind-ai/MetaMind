import logging
from .config import (
    LLM_CONFIG,
    TOM_AGENT_CONFIG,
    DOMAIN_AGENT_CONFIG,
    RESPONSE_AGENT_CONFIG,
    SOCIAL_MEMORY_CONFIG,
    MENTAL_STATE_TYPES,
)
from .llm_interface import OpenAILLM
from .memory import SocialMemory
from .agents import ToMAgent, DomainAgent, ResponseAgent
from .utils.helpers import setup_logger, parse_json_from_string
import datetime

logger = setup_logger("MetamindApp", level=logging.INFO)


class MetamindApplication:
    def __init__(self, custom_config=None):
        logger.info("正在初始化 Metamind 应用...")
        config = custom_config or {}
        self.llm_config = config.get("llm_config", LLM_CONFIG)
        self.llm = OpenAILLM(self.llm_config)
        logger.info(f"LLM 接口已初始化，使用模型: {self.llm_config['model_name']}")
        self.social_memory = SocialMemory(
            llm_interface=self.llm, config=SOCIAL_MEMORY_CONFIG
        )
        logger.info("社交记忆已初始化")
        self.tom_agent = ToMAgent(
            llm_interface=self.llm,
            social_memory_interface=self.social_memory,
            config=TOM_AGENT_CONFIG,
        )
        self.domain_agent = DomainAgent(
            llm_interface=self.llm,
            social_memory_interface=self.social_memory,
            config=DOMAIN_AGENT_CONFIG,
        )
        self.response_agent = ResponseAgent(
            llm_interface=self.llm, config=RESPONSE_AGENT_CONFIG
        )
        logger.info("代理 (ToM, Domain, Response) 已初始化")

    def process_user_input(
        self,
        user_utterance: str,
        conversation_context: list[str],
        user_id: str = "default_user",
    ) -> dict:
        logger.info(f"正在处理用户输入: '{user_utterance}'")
        logger.debug(f"当前对话上下文: {conversation_context}")
        results = {
            "user_utterance": user_utterance,
            "conversation_context_input": conversation_context,
            "tom_agent_hypotheses": [],
            "domain_agent_selected_hypothesis": None,
            "response_agent_details": None,
            "final_response": "我现在有点困惑，能否请您重新表述一下？",
            "social_memory_updated_summary": None,
            "error_message": None,
        }
        try:
            hypotheses_H_t = self.tom_agent.process(
                user_input=user_utterance, conversation_context=conversation_context
            )
            results["tom_agent_hypotheses"] = hypotheses_H_t
            if not hypotheses_H_t:
                logger.warning("ToM 代理没有生成任何假设")
                results["error_message"] = "ToM Agent did not generate any hypotheses."
            else:
                logger.info(f"ToM 代理生成了 {len(hypotheses_H_t)} 个假设")
                for i, h in enumerate(hypotheses_H_t):
                    logger.debug(
                        f"  假设 {i+1}: 类型='{h.get('type')}', 描述='{h.get('explanation')}'"
                    )
        except Exception as e:
            logger.error(f"ToM 代理出错: {e}", exc_info=True)
            results["error_message"] = f"Error in ToM Agent: {str(e)}"
            hypotheses_H_t = []
        selected_hypothesis = None
        if hypotheses_H_t:
            try:
                selected_hypothesis = self.domain_agent.process(
                    hypotheses=hypotheses_H_t,
                    user_input=user_utterance,
                    conversation_context=conversation_context,
                )
                results["domain_agent_selected_hypothesis"] = selected_hypothesis
                if (
                    not selected_hypothesis
                    or selected_hypothesis.get("type") == "Error"
                ):
                    logger.warning("领域代理没有选择合适的假设")
                    if hypotheses_H_t:
                        selected_hypothesis = hypotheses_H_t[0]
                        results["domain_agent_selected_hypothesis"] = (
                            selected_hypothesis
                        )
                        logger.info("回退到第一个 ToM 假设进行回复生成")
                    else:
                        results["error_message"] = (
                            results["error_message"] + "; "
                            if results["error_message"]
                            else ""
                        ) + "Domain Agent failed and no ToM fallback."
                        selected_hypothesis = None
                else:
                    logger.info(
                        f"领域代理选择了假设 (评分={selected_hypothesis.get('score', 0.0):.2f}): 类型='{selected_hypothesis.get('type')}', 描述='{selected_hypothesis.get('explanation')}'"
                    )
            except Exception as e:
                logger.error(f"领域代理出错: {e}", exc_info=True)
                results["error_message"] = (
                    results["error_message"] + "; " if results["error_message"] else ""
                ) + f"Error in Domain Agent: {str(e)}"
                if hypotheses_H_t:
                    selected_hypothesis = hypotheses_H_t[0]
                    results["domain_agent_selected_hypothesis"] = selected_hypothesis
                    logger.info("领域代理出错，回退到第一个 ToM 假设")
                else:
                    selected_hypothesis = None
        elif not results["error_message"]:
            results["error_message"] = (
                "ToM Agent returned no hypotheses, Domain Agent skipped."
            )
        if selected_hypothesis:
            try:
                social_memory_data_for_response = self.social_memory.get_summary(
                    user_id=user_id
                )
                if not isinstance(social_memory_data_for_response, dict):
                    social_memory_data_for_response = {
                        "summary": str(social_memory_data_for_response)
                    }
                response_details = self.response_agent.process(
                    selected_hypothesis=selected_hypothesis,
                    user_input=user_utterance,
                    conversation_context=conversation_context,
                    social_memory=social_memory_data_for_response,
                )
                results["response_agent_details"] = response_details
                results["final_response"] = response_details.get(
                    "response", "我不确定如何回复。"
                )
                logger.info(
                    f"回复代理生成: '{results['final_response']}' (修订次数: {response_details.get('revisions_done',0)})"
                )
            except Exception as e:
                logger.error(f"回复代理出错: {e}", exc_info=True)
                results["error_message"] = (
                    results["error_message"] + "; " if results["error_message"] else ""
                ) + f"Error in Response Agent: {str(e)}"
                results["final_response"] = "抱歉，我在制定回复时遇到了问题。"
        elif not results["error_message"]:
            results["error_message"] = "No hypothesis selected, Response Agent skipped."
            results["final_response"] = "我还在尝试处理您的请求。能提供更多细节吗？"
        try:
            self.social_memory.update_memory_from_interaction(
                user_id, user_utterance, results["final_response"], conversation_context
            )
            results["social_memory_updated_summary"] = self.social_memory.get_summary(
                user_id=user_id
            )
            if not isinstance(results["social_memory_updated_summary"], dict):
                results["social_memory_updated_summary"] = {
                    "summary": str(results["social_memory_updated_summary"])
                }
        except Exception as e:
            logger.error(f"更新社交记忆时出错: {e}", exc_info=True)
            results["error_message"] = (
                results["error_message"] + "; " if results["error_message"] else ""
            ) + f"Error updating social memory: {str(e)}"
        return results

    def get_user_memory_summary(self, user_id: str = "default_user") -> dict:
        try:
            summary = self.social_memory.get_summary(user_id)
            return {"summary": summary, "available": True}
        except Exception as e:
            logger.error(f"获取用户记忆摘要失败: {e}")
            return {"summary": "获取记忆失败", "available": False}

    def clear_user_memory(self, user_id: str = "default_user"):
        self.social_memory.clear_memory(user_id)
        logger.info(f"已清除用户 {user_id} 的记忆")

    def update_config(self, new_config: dict):
        if "llm_config" in new_config:
            self.llm_config.update(new_config["llm_config"])
            self.llm = OpenAILLM(self.llm_config)
            logger.info("LLM配置已更新")
        logger.info("配置已更新")
