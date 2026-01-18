def evaluate_consistency(outputs: list[dict]) -> dict:
    """
    Compares multiple pipeline outputs for semantic consistency.
    """

    successful = [
        o for o in outputs
        if o.get("status") == "SUCCESS" and "result" in o
    ]

    if len(successful) < 2:
        return {
            "consistent": True,
            "consistency_score": 1.0,
            "divergent_fields": [],
        }

    base = successful[0]["result"]
    divergent_fields = []

    for other in successful[1:]:
        for key in base:
            if base.get(key) != other["result"].get(key):
                divergent_fields.append(key)

    divergent_fields = list(set(divergent_fields))

    return {
        "consistent": len(divergent_fields) == 0,
        "divergent_fields": divergent_fields,
        "consistency_score": (
            1.0 if not divergent_fields else 0.0
        ),
    }
