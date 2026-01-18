from typing import List, Dict, Any, Optional
from dataclasses import dataclass


# ---------- Evaluation Result ----------

@dataclass
class EvaluationResult:
    success: bool
    error_type: Optional[str] = None
    error_message: Optional[str] = None


# ---------- Evaluator ----------

class OutputEvaluator:
    """
    Deterministic evaluation layer.
    LLM outputs are treated as UNTRUSTED until validated here.
    """

    REQUIRED_TOP_LEVEL_KEYS = {"decision", "reasoning", "evidence"}

    def evaluate(
        self,
        llm_output: Dict[str, Any],
        retrieved_docs: List[Dict[str, Any]],
    ) -> EvaluationResult:
        """
        Entry point for all evaluation checks.
        """

        # 1. Schema validation
        schema_result = self._validate_schema(llm_output)
        if not schema_result.success:
            return schema_result

        # 2. Evidence grounding validation
        evidence_result = self._validate_evidence(
            llm_output["evidence"],
            retrieved_docs,
        )
        if not evidence_result.success:
            return evidence_result

        return EvaluationResult(success=True)

    # ---------- Internal Checks ----------

    def _validate_schema(self, output: Dict[str, Any]) -> EvaluationResult:
        if not isinstance(output, dict):
            return EvaluationResult(
                success=False,
                error_type="SCHEMA_VIOLATION",
                error_message="LLM output is not a JSON object",
            )

        missing_keys = self.REQUIRED_TOP_LEVEL_KEYS - output.keys()
        if missing_keys:
            return EvaluationResult(
                success=False,
                error_type="SCHEMA_VIOLATION",
                error_message=f"Missing keys: {missing_keys}",
            )

        if not isinstance(output["decision"], str):
            return EvaluationResult(
                success=False,
                error_type="SCHEMA_VIOLATION",
                error_message="decision must be a string",
            )

        if not isinstance(output["reasoning"], str):
            return EvaluationResult(
                success=False,
                error_type="SCHEMA_VIOLATION",
                error_message="reasoning must be a string",
            )

        if not isinstance(output["evidence"], list):
            return EvaluationResult(
                success=False,
                error_type="SCHEMA_VIOLATION",
                error_message="evidence must be a list",
            )

        for idx, ev in enumerate(output["evidence"]):
            if not isinstance(ev, dict):
                return EvaluationResult(
                    success=False,
                    error_type="SCHEMA_VIOLATION",
                    error_message=f"Evidence item {idx} is not an object",
                )

            if "doc_id" not in ev or "quote" not in ev:
                return EvaluationResult(
                    success=False,
                    error_type="SCHEMA_VIOLATION",
                    error_message=f"Evidence item {idx} missing doc_id or quote",
                )

        return EvaluationResult(success=True)

    def _validate_evidence(
        self,
        evidence: List[Dict[str, str]],
        retrieved_docs: List[Dict[str, Any]],
    ) -> EvaluationResult:
        """
        Ensure all evidence quotes exist in retrieved documents.
        """

        doc_lookup = {
            doc["id"]: doc["content"]
            for doc in retrieved_docs
            if "id" in doc and "content" in doc
        }

        for idx, ev in enumerate(evidence):
            doc_id = ev["doc_id"]
            quote = ev["quote"]

            if doc_id not in doc_lookup:
                return EvaluationResult(
                    success=False,
                    error_type="UNSUPPORTED_EVIDENCE",
                    error_message=f"Evidence {idx} references unknown doc_id: {doc_id}",
                )

            if quote not in doc_lookup[doc_id]:
                return EvaluationResult(
                    success=False,
                    error_type="UNSUPPORTED_EVIDENCE",
                    error_message=f"Quote not found in document {doc_id}",
                )

        return EvaluationResult(success=True)
