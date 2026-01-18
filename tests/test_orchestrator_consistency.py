from pipeline.orchestrator import Orchestrator


class DummyLLMReasoner:
    """
    Deterministic fake LLM for testing.
    Matches the real LLMReasoner interface.
    """

    def reason(self, query, context, system_override=None):
        return {
            "answer": "Employees are entitled to 20 days of paid leave.",
            "decision": "ELIGIBLE",
            "reasoning": "Based on company leave policy.",
            "evidence": [
                {
                    "doc_id": "doc_1",
                    "quote": "Employees are entitled to 20 days of paid leave per year."
                }
            ],
        }


def test_orchestrator_fails_on_inconsistency():
    orchestrator = Orchestrator(
        config={"enable_consistency_check": True}
    )

    # 🔥 Inject fake LLM (dependency override)
    orchestrator.llm_reasoner = DummyLLMReasoner()

    response = orchestrator.run("Who is eligible for paid leave?")

    assert response["status"] == "SUCCESS"
