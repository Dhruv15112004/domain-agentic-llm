from openai import OpenAI
from config import OPENAI_API_KEY, DEFAULT_MODEL


class LLMClient:
    """
    Centralized LLM interface.
    All LLM interactions must go through this class.
    """

    def __init__(self, model: str = DEFAULT_MODEL):
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is not set.")

        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.model = model

    def generate(self, prompt: str, temperature: float = 0.7) -> str:
        """
        Simple text generation (legacy / basic use).
        """

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a helpful AI assistant."},
                {"role": "user", "content": prompt},
            ],
            temperature=temperature,
        )

        return response.choices[0].message.content.strip()

    def chat_completion(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.0,
    ) -> str:
        """
        Chat-based completion for agentic reasoning.
        Supports strict system instructions and controlled outputs.
        """

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
        )

        return response.choices[0].message.content.strip()
