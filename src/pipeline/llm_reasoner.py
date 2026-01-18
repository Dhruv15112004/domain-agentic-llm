import json
from typing import List, Dict, Any, Optional
from llm.client import LLMClient



class LLMReasoner:
    """
    Uses an LLM as a reasoning engine.
    Returns STRICT, schema-constrained JSON.
    """

    def __init__(self):
        self.llm = LLMClient()

    def reason(
        self,
        query: str,
        context: List[Dict[str, Any]],
        system_override: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Perform LLM-based reasoning with strict JSON output.
        """

        system_prompt = system_override or (
            "You are a decision-making AI agent.\n"
            "You MUST return only valid JSON.\n"
            "Do NOT include any text outside JSON.\n"
            "All claims MUST be supported by provided documents.\n"
        )

        evidence_text = "\n\n".join(
            f"[{doc['id']}]\n{doc['content']}"
            for doc in context
        )

        user_prompt = f"""
User Query:
{query}

Relevant Documents:
{evidence_text}

Task:
Based ONLY on the documents above:
- Make a decision
- Cite evidence using document IDs
- Quote exact supporting text

Return JSON in the following format:
{{
  "decision": "APPROVED | REJECTED | UNKNOWN",
  "reasoning": "concise explanation",
  "evidence": [
    {{
      "doc_id": "doc_id_here",
      "quote": "exact quoted text"
    }}
  ]
}}
"""

        response = self.llm.chat_completion(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.2,
        )

        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "decision": "UNKNOWN",
                "reasoning": "Invalid JSON returned by LLM",
                "evidence": [],
            }
