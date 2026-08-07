from agents.base_agent import BaseAgent
from utils.prompts import DOCUMENTATION_SYSTEM_PROMPT, DOCUMENTATION_USER_TEMPLATE

class DocumentationAgent(BaseAgent):
    """
    Documentation Agent:
    Consolidates technical outputs from all preceding agents into a master
    README.md, installation guide, user guide, and API documentation suite.
    """
    def __init__(self, groq_client):
        super().__init__(
            groq_client=groq_client,
            name="Documentation Agent",
            role="Technical Documentation & Handoff"
        )

    def execute(
        self,
        user_idea: str,
        pm_output: str,
        backend_output: str,
        frontend_output: str,
        tester_output: str,
        devops_output: str
    ) -> str:
        prompt = DOCUMENTATION_USER_TEMPLATE.format(
            user_idea=user_idea,
            pm_output=pm_output,
            backend_output=backend_output,
            frontend_output=frontend_output,
            tester_output=tester_output,
            devops_output=devops_output
        )
        return self._call_llm(
            prompt=prompt,
            system_prompt=DOCUMENTATION_SYSTEM_PROMPT,
            temperature=0.5
        )
