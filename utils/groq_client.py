import os
from typing import Optional
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv(), override=True)

class GroqClientWrapper:
    """
    Wrapper for Groq API interaction using Llama 3.3 70B model.
    """
    DEFAULT_MODEL = "llama-3.3-70b-versatile"

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        # Force reload dotenv to pick up any changes in .env file immediately
        load_dotenv(find_dotenv(), override=True)
        raw_key = api_key or os.getenv("GROQ_API_KEY", "")
        self.api_key = raw_key.strip().strip("'\"") if raw_key else ""
        self.model = model or os.getenv("GROQ_MODEL", self.DEFAULT_MODEL).strip()
        self.client = None

        if self.api_key:
            try:
                from groq import Groq
                self.client = Groq(api_key=self.api_key)
            except Exception as e:
                self.client = None

    def is_configured(self) -> bool:
        """Checks if the Groq API client is configured with a valid key."""
        return bool(self.api_key and self.client)

    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096
    ) -> str:
        """
        Generate completion from Groq API.
        """
        if not self.is_configured():
            if not self.api_key:
                raise ValueError("Groq API Key is missing. Please set GROQ_API_KEY in .env or provide it in the sidebar.")
            else:
                # Try re-initializing
                try:
                    from groq import Groq
                    self.client = Groq(api_key=self.api_key)
                except Exception as e:
                    raise RuntimeError(f"Failed to initialize Groq client: {str(e)}")

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            if response and response.choices:
                return response.choices[0].message.content
            return "Error: Received empty response from Groq API."
        except Exception as e:
            error_msg = str(e)
            if "api_key" in error_msg.lower() or "authentication" in error_msg.lower():
                raise ValueError("Invalid Groq API Key provided. Please check your credentials.")
            elif "rate_limit" in error_msg.lower():
                raise RuntimeError("Groq API rate limit exceeded. Please wait a moment and try again.")
            else:
                raise RuntimeError(f"Groq API Error: {error_msg}")
