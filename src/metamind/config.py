LLM_CONFIG = {
    "api_key": "sk-jBKKpw1tPxz7zX9962F886Fa222f41E8AbF800D273B22a17",
    "base_url": "http://115.182.62.174:18888/v1",
    "model_name": "gpt-4o",
    "temperature": 0.7,
    "max_tokens": 1000,
}
TOM_AGENT_CONFIG = {
    "hypothesis_count": 7,
    "target_diversity": 0.4,
    "evidence_threshold": "medium-high",
}
DOMAIN_AGENT_CONFIG = {"lambda": 0.7, "epsilon": 1e-10}
RESPONSE_AGENT_CONFIG = {"beta": 0.8, "utility_threshold": 0.9, "max_revisions": 3}
SOCIAL_MEMORY_CONFIG = {"memory_decay_rate": 0.05, "max_memory_items": 100}
MENTAL_STATE_TYPES = ["Belief", "Desire", "Intention", "Emotion", "Thought"]
