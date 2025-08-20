import logging
import math  # For log in information gain calculation
from typing import Dict, List, Any, Optional, Tuple, Union
from .utils.helpers import parse_json_from_string
from .prompts.prompt_templates import TOM_AGENT_PROMPTS, DOMAIN_AGENT_PROMPTS, RESPONSE_AGENT_PROMPTS
logger = logging.getLogger(__name__)

class BaseAgent:
    def __init__(self, config: Dict[str, Any], llm_interface: Any):
        self.config = config
        self.llm = llm_interface
    def _format_prompt(self, template: str, **kwargs) -> str:
        return template.format(**kwargs)
    def _parse_llm_response(self, response: str) -> Dict[str, Any]:
        return {"text": response}
    def _format_conversation_context(self, conversation_context: List[Union[str, Dict[str, str]]]) -> str:
        if not conversation_context:
            return "没有历史对话"
        formatted_history = []
        for turn in conversation_context:
            if isinstance(turn, dict):
                speaker = turn.get("speaker", "未知")
                utterance = turn.get("utterance", "")
            else:
                speaker = "用户" if len(formatted_history) % 2 == 0 else "助手"
                utterance = str(turn)
            formatted_history.append(f"{speaker}: {utterance}")
        return "\n".join(formatted_history)
    
class ToMAgent(BaseAgent):
    def __init__(self, config: Dict[str, Any], llm_interface: Any, social_memory_interface: Any):
        super().__init__(config, llm_interface)
        self.social_memory = social_memory_interface
        self.hypothesis_count = config.get('hypothesis_count', 7)
        self.tom_prompts = TOM_AGENT_PROMPTS 
        logger.info("ToM Agent 已初始化")
    def process(self, user_input: str, conversation_context: List[Dict[str, str]]) -> List[Dict[str, Any]]:
        hypotheses = []
        formatted_context = self._format_conversation_context(conversation_context)
        social_memory_summary = self.social_memory.get_summary(user_id="default_user")
        social_memory_text = social_memory_summary.get("summary", "") if isinstance(social_memory_summary, dict) else str(social_memory_summary)
        for i in range(self.hypothesis_count):
            current_focus_type = self._get_next_hypothesis_type_focus(i)
            prompt = self._format_prompt(
                template=self.tom_prompts["mental_state_hypothesis_generation"],
                C_t=formatted_context,
                u_t=user_input,
                M_t=social_memory_text,
                T_focus=current_focus_type
            )
            raw_hypothesis = self.llm.generate(prompt)
            parsed_hypothesis = self._parse_hypothesis_generation(raw_hypothesis, i, expected_type=current_focus_type)
            if parsed_hypothesis:
                hypotheses.append(parsed_hypothesis)
        return hypotheses
    def _get_next_hypothesis_type_focus(self, index: int) -> str:
        types = ["Belief", "Desire", "Intention", "Emotion", "Thought"]
        return types[index % len(types)]
    def _parse_hypothesis_generation(self, llm_response: str, hypothesis_index: int, expected_type: Optional[str] = None) -> Optional[Dict[str, Any]]:
        try:
            lines = llm_response.strip().split('\n')
            hypothesis_data = {}
            for line in lines:
                if ":" in line:
                    key, value = line.split(":", 1)
                    key = key.strip().lower()
                    value = value.strip()
                    if key == "type":
                        hypothesis_data["type"] = value
                    elif key == "description":
                        hypothesis_data["explanation"] = value
                    elif key == "confidence":
                        try:
                            hypothesis_data["confidence"] = float(value)
                        except ValueError:
                            hypothesis_data["confidence"] = 0.5
                    elif key == "evidence":
                        hypothesis_data["evidence"] = value
            if "explanation" not in hypothesis_data:
                hypothesis_data["explanation"] = llm_response.strip()
            if "type" not in hypothesis_data and expected_type:
                hypothesis_data["type"] = expected_type
            elif "type" not in hypothesis_data:
                hypothesis_data["type"] = "Unknown"
            return {
                "id": f"hyp_{hypothesis_index + 1}",
                "explanation": hypothesis_data.get("explanation"),
                "type": hypothesis_data.get("type"),
                "confidence": hypothesis_data.get("confidence", 0.5),
                "evidence": hypothesis_data.get("evidence", "N/A")
            }
        except Exception as e:
            logger.error(f"解析假设时出错: {e}\n响应: {llm_response}")
            return None
        
class DomainAgent(BaseAgent):
    def __init__(self, config: Dict[str, Any], llm_interface: Any, social_memory_interface: Any):
        super().__init__(config, llm_interface)
        self.social_memory = social_memory_interface
        self.lambda_weight = config.get('lambda_weight', 0.6)
        self.domain_prompts = DOMAIN_AGENT_PROMPTS
        self.epsilon = 1e-9  # Small constant for log stability
        logger.info("Domain Agent 已初始化")
    def process(self, hypotheses: List[Dict], user_input: str, conversation_context: List[Dict[str, str]]) -> Dict[str, Any]:
        try:
            if not hypotheses:
                return {"type": "Error", "explanation": "没有可用的假设"}
            refined_hypotheses = []
            for h_i in hypotheses:
                refined_h_i = self._refine_hypothesis_with_constraints(h_i)
                refined_h_i["original_hypothesis_id"] = h_i.get("id")
                refined_hypotheses.append(refined_h_i)
            selected_hypothesis = self._select_hypothesis(refined_hypotheses, user_input, conversation_context)
            logger.debug(f"Domain Agent 选择了假设: {selected_hypothesis.get('type')}")
            return selected_hypothesis
        except Exception as e:
            logger.error(f"Domain Agent 处理时出错: {e}")
            return {"type": "Error", "explanation": f"领域选择时出错: {str(e)}"}
        
    def _refine_hypothesis_with_constraints(self, hypothesis: Dict[str, Any], domain_rules: Dict[str, Any] = {}) -> Dict[str, Any]:
        prompt = self._format_prompt(
            template=self.domain_prompts.get("constraint_refinement", self.domain_prompts["conditional_probability"]),
            h_i_explanation=hypothesis["explanation"],
            h_i_type=hypothesis["type"],
            h_i_id=hypothesis.get("id", "N/A"),
            domain_rule_type="Cultural",
            constraint_specifications=str(domain_rules.get("cultural", []))
        )
        response = self.llm.generate(prompt)
        refined_data = self._parse_refinement_response(response)
        hypothesis.update(refined_data)
        logger.debug(f"[DomainAgent] Refining hypothesis: {hypothesis.get('id')}")
        hypothesis["explanation"] = "(Refined by DomainAgent) " + hypothesis.get("explanation", "")
        return hypothesis

    def _select_hypothesis(self, refined_hypotheses: List[Dict[str, Any]], user_input: str, 
                           conversation_context: List[Dict[str, str]]) -> Dict[str, Any]:
        if not refined_hypotheses:
            return {"explanation": "没有找到合适的假设。", "type": "Error", "score": -1}
        best_hypothesis = None
        max_score = -float('inf')       
        formatted_context = self._format_conversation_context(conversation_context)
        social_memory_summary = self.social_memory.get_summary(user_id="default_user")
        social_memory_text = social_memory_summary.get("summary", "") if isinstance(social_memory_summary, dict) else str(social_memory_summary)
        for h_tilde_i in refined_hypotheses:
            p_cond = self._get_conditional_probability(h_tilde_i, user_input, formatted_context, social_memory_text)
            p_prior = self._get_prior_probability(h_tilde_i)
            ig_i = math.log(p_cond + self.epsilon) - math.log(p_prior + self.epsilon)
            score_i = (self.lambda_weight * p_cond) + ((1 - self.lambda_weight) * ig_i)
            h_tilde_i['score'] = score_i 
            h_tilde_i['p_cond'] = p_cond
            h_tilde_i['p_prior'] = p_prior
            h_tilde_i['ig'] = ig_i
            h_tilde_i['selected_by'] = 'domain_agent'
            if score_i > max_score:
                max_score = score_i
                best_hypothesis = h_tilde_i                
        return best_hypothesis if best_hypothesis else refined_hypotheses[0]  # Fallback

    def _get_conditional_probability(self, hypothesis: Dict[str, Any], user_input: str, 
                                     formatted_context: str, social_memory_text: str) -> float:
        prompt = self._format_prompt(
            template=self.domain_prompts["conditional_probability"],
            h_tilde_i_explanation=hypothesis["explanation"],
            h_tilde_i_type=hypothesis["type"],
            u_t=user_input,
            C_t=formatted_context,
            M_t=social_memory_text
        )
        response = self.llm.generate(prompt)
        return self._parse_probability_response(response)

    def _get_prior_probability(self, hypothesis: Dict[str, Any]) -> float:
        prompt = self._format_prompt(
            template=self.domain_prompts["prior_probability"],
            h_tilde_i_explanation=hypothesis["explanation"],
            h_tilde_i_type=hypothesis["type"]
        )
        response = self.llm.generate(prompt)
        return self._parse_probability_response(response)

    def _parse_probability_response(self, llm_response: str) -> float:
        try:
            return float(llm_response.strip())
        except ValueError:
            return 0.5 

    def _parse_refinement_response(self, llm_response: str) -> Dict[str, Any]:
        return {
            "explanation": "Parsed refined explanation: " + llm_response,
            "modification_log": {"parsed_log": "details..."}
        }  
    
class ResponseAgent(BaseAgent):
    def __init__(self, config: Dict[str, Any], llm_interface: Any):
        super().__init__(config, llm_interface)
        self.beta = config.get('beta', 0.8)
        self.utility_threshold = config.get('utility_threshold', 0.9)
        self.max_revisions = config.get('max_revisions', 3)
        logger.info("Response Agent 已初始化")
    def process(self, selected_hypothesis: Dict, user_input: str, 
                conversation_context: List[Dict[str, str]], social_memory: Dict) -> Dict[str, Any]:
        try:
            response = self._generate_response(selected_hypothesis, user_input, social_memory)
            validation_result = self._validate_response(response, selected_hypothesis, 
                                                      user_input, conversation_context, social_memory)
            revision_count = 0
            while validation_result.get("utility", 0) < self.utility_threshold and revision_count < self.max_revisions:
                logger.info(f"效用 {validation_result.get('utility', 0)} < {self.utility_threshold}. 正在优化回复 (修订 {revision_count + 1})")
                response, validation_result = self._optimize_response(response, validation_result, 
                                                                    selected_hypothesis, user_input, 
                                                                    conversation_context, social_memory)
                revision_count += 1
            return {
                "response": response,
                "validation": validation_result,
                "revisions_done": revision_count
            }
        except Exception as e:
            logger.error(f"Response Agent 处理时出错: {e}")
            return {
                "response": "抱歉，我在处理您的请求时遇到了问题。能否请您重新表述一下？",
                "error": str(e)
            }
    def _generate_response(self, hypothesis: Dict[str, Any], user_input: str, 
                         social_memory: Dict[str, Any]) -> str:
        prompt = self._format_prompt(
            template=RESPONSE_AGENT_PROMPTS["response_synthesis"],
            u_t=user_input,
            M_t=str(social_memory),
            h_tilde_type=hypothesis.get("type"),
            h_tilde_explanation=hypothesis.get("explanation")
        )
        return self.llm.generate(prompt)
    def _validate_response(self, response: str, hypothesis: Dict[str, Any], 
                         user_input: str, conversation_context: List[Dict[str, str]], 
                         social_memory: Dict[str, Any]) -> Dict[str, Any]:
        formatted_context = self._format_conversation_context(conversation_context)
        prompt = self._format_prompt(
            template=RESPONSE_AGENT_PROMPTS["response_validation"],
            o_t=response,
            u_t=user_input,
            C_t=formatted_context,
            M_t=str(social_memory),
            h_tilde_explanation=hypothesis.get("explanation", ""),
            h_tilde_type=hypothesis.get("type", ""),
            beta=self.beta
        )
        validation_response = self.llm.generate(prompt)
        return self._parse_validation_results(validation_response)
    def _optimize_response(self, original_response: str, validation_result: Dict[str, Any], 
                         hypothesis: Dict[str, Any], user_input: str, 
                         conversation_context: List[Dict[str, str]], 
                         social_memory: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
        critique = validation_result.get("critique", "没有具体的改进建议")
        formatted_context = self._format_conversation_context(conversation_context)
        prompt = self._format_prompt(
            template=RESPONSE_AGENT_PROMPTS["response_optimization"],
            original_response=original_response,
            critique=critique,
            u_t=user_input,
            C_t=formatted_context,
            M_t=str(social_memory),
            h_tilde_explanation=hypothesis.get("explanation", ""),
            h_tilde_type=hypothesis.get("type", "")
        )
        optimized_response = self.llm.generate(prompt)
        new_validation_result = self._validate_response(optimized_response, hypothesis, user_input, 
                                                      conversation_context, social_memory)
        return optimized_response, new_validation_result
    def _parse_validation_results(self, llm_response: str) -> Dict[str, Any]:
        results = {
            "utility": 0.0,
            "critique": "解析失败",
            "empathy": 0.0,
            "coherence": 0.0
        }
        try:
            lines = llm_response.strip().split('\n')
            for line in lines:
                if ":" in line:
                    key, value = line.split(":", 1)
                    key = key.strip().lower()
                    value = value.strip()
                    if key in ["同理心", "empathy"]:
                        results["empathy"] = float(value)
                    elif key in ["连贯性", "coherence"]:
                        results["coherence"] = float(value)
                    elif key in ["实用性", "utility"]:
                        results["utility"] = float(value)
                    elif key in ["建议", "critique"]:
                        results["critique"] = value
            if results["utility"] == 0.0 and results["empathy"] > 0 and results["coherence"] > 0:
                results["utility"] = (self.beta * results["empathy"]) + ((1 - self.beta) * results["coherence"])
        except Exception as e:
            logger.error(f"解析验证结果时出错: {e}\n响应: {llm_response}")
            results["utility"] = 0.1
            results["critique"] = f"解析错误: {e}"
        return results