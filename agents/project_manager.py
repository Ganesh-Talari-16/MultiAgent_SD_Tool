from agents.base_agent import BaseAgent
from utils.prompts import PM_SYSTEM_PROMPT, PM_USER_TEMPLATE

class ProjectManagerAgent(BaseAgent):
    """
    Project Manager Agent:
    Analyzes user requirements, defines project scope, suggests system architecture,
    creates feature breakdown, and generates development roadmap.
    """
    def __init__(self, groq_client):
        super().__init__(
            groq_client=groq_client,
            name="Project Manager Agent",
            role="Requirements Analysis & Solutions Architecture"
        )

    def execute(self, user_idea: str) -> str:
        prompt = PM_USER_TEMPLATE.format(user_idea=user_idea)
        return self._call_llm(
            prompt=prompt,
            system_prompt=PM_SYSTEM_PROMPT,
            temperature=0.6
        )
