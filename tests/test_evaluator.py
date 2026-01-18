from pipeline.evaluator import OutputEvaluator

def test_valid_output_passes():
    evaluator = OutputEvaluator()

    llm_output = {
        "decision": "APPROVED",
        "reasoning": "Employee completed probation",
        "evidence": [
            {
                "doc_id": "doc_0",
                "quote": "Employees are entitled to 20 days of paid leave per year."
            }
        ]
    }

    retrieved_docs = [
        {
            "id": "doc_0",
            "content": "Employees are entitled to 20 days of paid leave per year."
        }
    ]

    result = evaluator.evaluate(llm_output, retrieved_docs)

    assert result.success is True

def test_missing_key_fails():
    evaluator = OutputEvaluator()

    llm_output = {
        "decision": "APPROVED",
        "reasoning": "Employee completed probation"
        # ❌ evidence missing
    }

    retrieved_docs = []

    result = evaluator.evaluate(llm_output, retrieved_docs)

    assert result.success is False
    assert result.error_type == "SCHEMA_VIOLATION"

def test_fake_doc_id_fails():
    evaluator = OutputEvaluator()

    llm_output = {
        "decision": "APPROVED",
        "reasoning": "Employee completed probation",
        "evidence": [
            {
                "doc_id": "doc_999",
                "quote": "Fake quote"
            }
        ]
    }

    retrieved_docs = [
        {
            "id": "doc_0",
            "content": "Employees are entitled to 20 days of paid leave per year."
        }
    ]

    result = evaluator.evaluate(llm_output, retrieved_docs)

    assert result.success is False
    assert result.error_type == "UNSUPPORTED_EVIDENCE"

def test_quote_not_in_document_fails():
    evaluator = OutputEvaluator()

    llm_output = {
        "decision": "APPROVED",
        "reasoning": "Employee completed probation",
        "evidence": [
            {
                "doc_id": "doc_0",
                "quote": "This text does not exist"
            }
        ]
    }

    retrieved_docs = [
        {
            "id": "doc_0",
            "content": "Employees are entitled to 20 days of paid leave per year."
        }
    ]

    result = evaluator.evaluate(llm_output, retrieved_docs)

    assert result.success is False
    assert result.error_type == "UNSUPPORTED_EVIDENCE"
