from agents.base_agent import BaseAgent
from utils.prompts import DEVOPS_SYSTEM_PROMPT, DEVOPS_USER_TEMPLATE

class DevOpsAgent(BaseAgent):
    """
    DevOps Agent:
    Generates Dockerfile, docker-compose.yml, CI/CD pipeline configurations,
    deployment strategies, and observability/monitoring setup.
    """
    def __init__(self, groq_client):
        super().__init__(
            groq_client=groq_client,
            name="DevOps Agent",
            role="Containerization, CI/CD & Infrastructure"
        )

    def execute(self, backend_output: str, frontend_output: str, user_idea: str) -> str:
        prompt = DEVOPS_USER_TEMPLATE.format(
            backend_output=backend_output,
            frontend_output=frontend_output,
            user_idea=user_idea
        )
        return self._call_llm(
            prompt=prompt,
            system_prompt=DEVOPS_SYSTEM_PROMPT,
            temperature=0.4
        )
