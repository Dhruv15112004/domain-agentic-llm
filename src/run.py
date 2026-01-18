from pipeline.orchestrator import Orchestrator

if __name__ == "__main__":
    orchestrator = Orchestrator()
    query = "Who is eligible for paid leave?"
    result = orchestrator.run(query)

    print("\n=== AGENT OUTPUT ===")
    print(result)
