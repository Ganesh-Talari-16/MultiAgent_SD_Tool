from agents.base_agent import BaseAgent
from utils.prompts import BACKEND_SYSTEM_PROMPT, BACKEND_USER_TEMPLATE

class BackendAgent(BaseAgent):
    """
    Backend Agent:
    Designs database schema, defines API endpoints, generates backend folder structure,
    suggests authentication mechanisms, and provides sample backend code.
    """
    def __init__(self, groq_client):
        super().__init__(
            groq_client=groq_client,
            name="Backend Agent",
            role="Database Architecture & API Engineering"
        )

    def execute(self, pm_output: str, user_idea: str) -> str:
        prompt = BACKEND_USER_TEMPLATE.format(
            pm_output=pm_output,
            user_idea=user_idea
        )
        return self._call_llm(
            prompt=prompt,
            system_prompt=BACKEND_SYSTEM_PROMPT,
            temperature=0.5
        )
