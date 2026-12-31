import asyncio
from functools import wraps


def retry_async(
    max_attempts: int = 3,
    delay: float = 1.0
):
    def decorator(func):

        @wraps(func)
        async def wrapper(*args, **kwargs):

            last_error = None

            for attempt in range(1, max_attempts + 1):
                try:
                    return await func(*args, **kwargs)

                except Exception as error:
                    last_error = error

                    print(
                        f"Attempt {attempt}/{max_attempts} failed: {error}"
                    )

                    if attempt < max_attempts:
                        await asyncio.sleep(delay * attempt)

            raise RuntimeError(
                f"Operation failed after {max_attempts} attempts."
            ) from last_error

        return wrapper

    return decorator
