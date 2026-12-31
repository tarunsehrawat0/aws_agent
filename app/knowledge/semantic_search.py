import logging
import math

from app.knowledge.embeddings import create_embedding
from app.knowledge.long_memory import get_all_embedded_memories

logger = logging.getLogger(__name__)


async def search_semantic_memory(
    session_id: str,
    query: str,
    top_k: int = 5
) -> list[dict]:
    if not session_id.strip():
        raise ValueError("Session ID cannot be empty.")
    if not query.strip():
        raise ValueError("Search query cannot be empty.")
    if top_k <= 0:
        raise ValueError("Search limit must be greater than zero.")

    memories = get_all_embedded_memories(session_id)
    if not memories:
        return []

    query_embedding = await create_embedding(query)
    query_norm = math.sqrt(sum(value * value for value in query_embedding))
    if query_norm == 0:
        raise RuntimeError("The search query produced an empty embedding.")

    ranked_memories = []
    for memory in memories:
        embedding = memory["embedding"]
        if len(embedding) != len(query_embedding):
            logger.warning(
                "Skipping memory %s because its embedding dimensions do not match.",
                memory["id"]
            )
            continue

        memory_norm = math.sqrt(sum(value * value for value in embedding))
        if memory_norm == 0:
            logger.warning(
                "Skipping memory %s because its embedding is empty.",
                memory["id"]
            )
            continue

        similarity = sum(
            query_value * memory_value
            for query_value, memory_value in zip(query_embedding, embedding)
        ) / (query_norm * memory_norm)

        ranked_memories.append({
            **{key: value for key, value in memory.items() if key != "embedding"},
            "similarity": similarity
        })

    ranked_memories.sort(
        key=lambda memory: memory["similarity"],
        reverse=True
    )
    return ranked_memories[:top_k]
