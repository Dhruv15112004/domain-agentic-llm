import json
from datetime import datetime
from typing import Dict, Any


class FailureLogger:
    """
    Structured failure logger for evaluation and reliability analysis.
    """

    def __init__(self, log_file: str = "llm_failures.log"):
        self.log_file = log_file

    def log(
        self,
        query: str,
        intent: Dict[str, Any],
        error_type: str,
        error_message: str,
        llm_output: Dict[str, Any],
        retrieved_docs,
        stage: str,
    ):
        record = {
            "timestamp": datetime.utcnow().isoformat(),
            "query": query,
            "intent": intent,
            "error_type": error_type,
            "error_message": error_message,
            "llm_output": llm_output,
            "retrieved_docs": retrieved_docs,
            "stage": stage,
        }

        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")
