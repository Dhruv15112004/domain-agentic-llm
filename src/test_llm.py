from llm.client import LLMClient

print("DEBUG: test_llm.py started")


if __name__ == "__main__":
    print("DEBUG: inside main block")

    llm = LLMClient()
    print("DEBUG: LLMClient initialized")

    response = llm.generate("Explain what an LLM pipeline is in simple terms.")
    print("DEBUG: LLM response received")

    print("\nFINAL OUTPUT:\n")
    print(response)
