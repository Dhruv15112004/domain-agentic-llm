def compute_confidence(consistency_score: float, grounding_score: float) -> float:
    return round(0.7 * consistency_score + 0.3 * grounding_score, 2)
