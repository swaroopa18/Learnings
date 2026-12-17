
import random
from functools import wraps

def retry(*args, **kwargs):
    max_retries = kwargs.get("max_retries", 5)

    def _retry(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    print(f"Attempt {attempt + 1}")
                    return func(*args, **kwargs)
                except Exception as e:
                    print(f"Failed: {e}")

            raise RuntimeError("All attempts failed")

        return wrapper
    return _retry


# Mock function that randomly fails
@retry(max_retries=5)
def mock_api():
    if random.random() < 0.7:
        raise ConnectionError("API connection failed!")

    return "API call successful!"


# Execute
try:
    result = mock_api()
    print(result)
except RuntimeError as e:
    print(e)
