from agents.base_agent import BaseAgent
from utils.prompts import FRONTEND_SYSTEM_PROMPT, FRONTEND_USER_TEMPLATE

class FrontendAgent(BaseAgent):
    """
    Frontend Agent:
    Designs UI wireframes, builds component architecture, defines user navigation flows,
    and produces production-grade frontend sample code.
    """
    def __init__(self, groq_client):
        super().__init__(
            groq_client=groq_client,
            name="Frontend Agent",
            role="UI/UX & Frontend Engineering"
        )

    def execute(self, pm_output: str, backend_output: str, user_idea: str) -> str:
        prompt = FRONTEND_USER_TEMPLATE.format(
            pm_output=pm_output,
            backend_output=backend_output,
            user_idea=user_idea
        )
        return self._call_llm(
            prompt=prompt,
            system_prompt=FRONTEND_SYSTEM_PROMPT,
            temperature=0.6
        )
