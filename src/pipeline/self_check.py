from typing import Dict, Any


class SelfCritique:
    """
    Single-pass self-correction helper.
    Never loops. Never decides success.
    """

    def critique(
        self,
        llm_reasoner,
        original_query: str,
        retrieved_docs,
        previous_output: Dict[str, Any],
        error_message: str,
    ) -> Dict[str, Any]:
        """
        Ask the LLM to fix its previous output based on a concrete failure.
        """

        critique_prompt = f"""
You previously produced the following JSON output:

{previous_output}

The system rejected this output for the following reason:
{error_message}

Rules:
- Return ONLY valid JSON
- Follow the required schema exactly
- Use ONLY the provided documents as evidence
- Do NOT invent document IDs or quotes

Fix the output.
"""

        return llm_reasoner.reason(
            query=original_query,
            context=retrieved_docs,
            system_override=critique_prompt,
        )
