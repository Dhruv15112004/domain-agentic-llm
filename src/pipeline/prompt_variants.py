def generate_variants(base_prompt: str) -> list[str]:
    return [
        base_prompt,
        f"Answer strictly based on retrieved context.\n{base_prompt}",
        f"{base_prompt}\nEnsure reasoning is concise and factual.",
    ]
