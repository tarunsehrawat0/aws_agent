from openai import AsyncOpenAI

from app.config import (
    OPENAI_API_KEY,
    OPENAI_EMBEDDING_MODEL
)

client = AsyncOpenAI(api_key=OPENAI_API_KEY)


async def create_embedding(text: str) -> list[float]:
    """
    Convert text into a numerical vector using OpenAI.
    """

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Text cannot be empty.")

    try:
        response = await client.embeddings.create(
            model=OPENAI_EMBEDDING_MODEL,
            input=text
        )

        return response.data[0].embedding

    except Exception as error:
        print(f"Embedding error: {error}")

        raise RuntimeError(
            "Unable to create text embedding."
        ) from error