from openai import AsyncOpenAI, AuthenticationError
from app.config import OPENAI_API_KEY, OPENAI_MODEL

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