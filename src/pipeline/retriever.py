from typing import List


class Retriever:
    """
    Keyword-based retriever.
    Responsible for selecting relevant chunks from documents.
    """

    def __init__(self, top_k: int = 2):
        self.top_k = top_k

    def retrieve(self, query: str, chunks: List[str]) -> List[str]:
        scored_chunks = []

        for chunk in chunks:
            score = sum(
                word.lower() in chunk.lower()
                for word in query.split()
            )
            scored_chunks.append((score, chunk))

        scored_chunks.sort(reverse=True, key=lambda x: x[0])

        return [
            chunk for score, chunk in scored_chunks[: self.top_k]
            if score > 0
        ]
