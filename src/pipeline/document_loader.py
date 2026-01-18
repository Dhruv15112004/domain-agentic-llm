from pathlib import Path


def load_text_documents(directory: str) -> list[str]:
    documents = []
    path = Path(directory)

    for file in path.glob("*.txt"):
        with open(file, "r", encoding="utf-8") as f:
            documents.append(f.read())

    return documents
