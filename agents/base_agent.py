from abc import ABC, abstractmethod
from typing import Dict, Any
from utils.groq_client import GroqClientWrapper

class BaseAgent(ABC):
    """
    Abstract Base Agent Class for AI Tech Team agents.
    """
    def __init__(self, groq_client: GroqClientWrapper, name: str, role: str):
        self.groq_client = groq_client
        self.name = name
        self.role = role

    @abstractmethod
    def execute(self, **kwargs: Any) -> str:
        """
        Execute the agent's core responsibility using LLM prompt engineering.
        """
        pass

    def _call_llm(self, prompt: str, system_prompt: str, temperature: float = 0.7) -> str:
        """
        Internal wrapper to call Groq client.
        """
        return self.groq_client.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=temperature
        )
