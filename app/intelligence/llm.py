import logging

from openai import (
    APIConnectionError,
    APIStatusError,
    AsyncOpenAI,
    AuthenticationError,
    RateLimitError,
)
from app.config import OPENAI_API_KEY, OPENAI_MODEL

logger = logging.getLogger(__name__)
client = AsyncOpenAI(api_key=OPENAI_API_KEY)


async def generate_response(user_message: str) -> str:
    try:
        response = await client.responses.create(
            model=OPENAI_MODEL,
            instructions=(
                "You are a helpful general-purpose AI agent. "
                "Give clear, accurate and useful answers."
            ),
            input=user_message
        )

        return response.output_text

    except AuthenticationError as error:
        raise RuntimeError(
            "OpenAI rejected the API key. Check OPENAI_API_KEY in .env and restart the server."
        ) from error
    except Exception as error:
        print(f"OpenAI API request failed ({type(error).__name__}).")
        raise RuntimeError(
            "Unable to generate an AI response. Check the server log for the provider error."
        ) from error

async def generate_response_with_context(messages: list) -> str:
    try:
        response = await client.responses.create(
            model=OPENAI_MODEL,
            input=messages
        )

        return response.output_text

    except AuthenticationError as error:
        logger.error("Contextual OpenAI request failed: authentication rejected")
        raise RuntimeError(
            "OpenAI rejected the API key. Replace OPENAI_API_KEY in .env and restart the server."
        ) from error
    except RateLimitError as error:
        logger.error("Contextual OpenAI request failed: rate limit or quota")
        raise RuntimeError(
            "OpenAI rate limit or quota exceeded. Check API usage and billing, then retry."
        ) from error
    except APIConnectionError as error:
        logger.error("Contextual OpenAI request failed: connection error")
        raise RuntimeError(
            "Could not connect to OpenAI. Check network access and retry."
        ) from error
    except APIStatusError as error:
        logger.error(
            "Contextual OpenAI request failed with HTTP status %s",
            error.status_code
        )
        if error.status_code == 403:
            detail = "OpenAI denied access. Check project permissions and model access."
        elif error.status_code == 400:
            detail = "OpenAI rejected the request. Check the configured model and request input."
        else:
            detail = (
                f"OpenAI returned HTTP {error.status_code}. "
                "Check the provider status and retry."
            )
        raise RuntimeError(detail) from error
    except Exception as error:
        logger.error(
            "Contextual OpenAI request failed unexpectedly (%s)",
            type(error).__name__
        )
        raise RuntimeError(
            "Unexpected error while generating an AI response. Check the server logs."
        ) from error
