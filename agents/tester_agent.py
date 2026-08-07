from agents.base_agent import BaseAgent
from utils.prompts import TESTER_SYSTEM_PROMPT, TESTER_USER_TEMPLATE

class TesterAgent(BaseAgent):
    """
    Tester Agent:
    Generates test plans, automated unit/integration test cases, edge case handling matrices,
    and security validation checklists.
    """
    def __init__(self, groq_client):
        super().__init__(
            groq_client=groq_client,
            name="Tester Agent",
            role="QA Automation & Security Auditing"
        )

    def execute(self, pm_output: str, backend_output: str, frontend_output: str) -> str:
        prompt = TESTER_USER_TEMPLATE.format(
            pm_output=pm_output,
            backend_output=backend_output,
            frontend_output=frontend_output
        )
        return self._call_llm(
            prompt=prompt,
            system_prompt=TESTER_SYSTEM_PROMPT,
            temperature=0.4
        )
