class IntentClassifier:
    """
    Rule-based intent classifier.
    """

    def __init__(self):
        self.intent_keywords = {
            "leave_policy": ["leave", "paid leave", "pto", "vacation"],
        }

    def classify(self, query: str):
        query_lower = query.lower()

        for intent, keywords in self.intent_keywords.items():
            for keyword in keywords:
                if keyword in query_lower:
                    return {
                        "intent": intent,
                        "confidence": 0.8
                    }

        return {
            "intent": "unknown",
            "confidence": 0.0
        }
