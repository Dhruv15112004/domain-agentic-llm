from pipeline.intent import IntentClassifier
from pipeline.retriever import Retriever
from pipeline.llm_reasoner import LLMReasoner
from pipeline.evaluator import OutputEvaluator
from pipeline.self_check import SelfCritique
from pipeline.logger import FailureLogger
from pipeline.prompt_variants import generate_variants
from pipeline.consistency import evaluate_consistency


class Orchestrator:
    """
    Agent control plane.
    Owns trust decisions for LLM outputs.
    """

    def __init__(self, config=None):
        self.intent_classifier = IntentClassifier()
        self.retriever = Retriever()
        self.llm_reasoner = LLMReasoner()
        self.evaluator = OutputEvaluator()
        self.self_critique = SelfCritique()
        self.logger = FailureLogger()
        self.config = config or {}

        # Temporary static corpus (Day 3 grounding)
        self.chunks = [
            "Employees are entitled to 20 days of paid leave per year.",
            "Unused leave cannot be carried forward.",
            "Employees on probation are not eligible for paid leave.",
        ]

    def _run_single(self, query: str):
        """
        Executes ONE deterministic pipeline pass.
        Used by consistency testing to avoid logic duplication.
        """

        intent_result = self.intent_classifier.classify(query)

        if intent_result["intent"] == "unknown":
            return {
                "status": "FAILED",
                "error_type": "UNSUPPORTED_INTENT",
                "error_message": "Intent not supported",
            }

        retrieved_chunks = self.retriever.retrieve(query, self.chunks)

        retrieved_docs = [
            {"id": f"doc_{idx}", "content": chunk}
            for idx, chunk in enumerate(retrieved_chunks)
        ]

        llm_output = self.llm_reasoner.reason(
            query=query,
            context=retrieved_docs,
        )

        evaluation = self.evaluator.evaluate(
            llm_output=llm_output,
            retrieved_docs=retrieved_docs,
        )

        if evaluation.success:
            return {
                "status": "SUCCESS",
                "intent": intent_result,
                "retrieved_docs": retrieved_docs,
                "result": llm_output,
            }

        # 🔁 Bounded self-correction
        self.logger.log(
            query=query,
            intent=intent_result,
            error_type=evaluation.error_type,
            error_message=evaluation.error_message,
            llm_output=llm_output,
            retrieved_docs=retrieved_docs,
            stage="initial",
        )

        corrected = self.self_critique.critique(
            llm_reasoner=self.llm_reasoner,
            original_query=query,
            retrieved_docs=retrieved_docs,
            previous_output=llm_output,
            error_message=evaluation.error_message,
        )

        retry_eval = self.evaluator.evaluate(
            llm_output=corrected,
            retrieved_docs=retrieved_docs,
        )

        if not retry_eval.success:
            self.logger.log(
                query=query,
                intent=intent_result,
                error_type=retry_eval.error_type,
                error_message=retry_eval.error_message,
                llm_output=corrected,
                retrieved_docs=retrieved_docs,
                stage="retry",
            )

            return {
                "status": "FAILED",
                "error_type": retry_eval.error_type,
                "error_message": retry_eval.error_message,
            }

        return {
            "status": "SUCCESS",
            "intent": intent_result,
            "retrieved_docs": retrieved_docs,
            "result": corrected,
            "note": "self-corrected",
        }

    def run(self, query: str):
        """
        Public entry point.
        Optionally performs consistency checks.
        """

        # 🚦 Consistency mode
        if self.config.get("enable_consistency_check"):
            variants = generate_variants(query)
            outputs = [self._run_single(v) for v in variants]

            consistency = evaluate_consistency(outputs)

            if not consistency["consistent"]:
                self.logger.log_inconsistency(
                    query=query,
                    consistency=consistency,
                    outputs=outputs,
                )
                return {
                    "status": "FAILED",
                    "error_type": "INCONSISTENT_OUTPUT",
                    "details": consistency,
                }

            return {
                "status": "SUCCESS",
                "consistency_score": consistency["consistency_score"],
                "result": outputs[0]["result"],
            }

        # 🚀 Normal single-pass execution
        return self._run_single(query)
