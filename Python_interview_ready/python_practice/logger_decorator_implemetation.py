
import time
import functools
from datetime import datetime

def logger(func):

    @functools.wraps(func)
    def wrapper(*args, **kwargs):

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        print("\n========== FUNCTION LOG ==========")
        print("Timestamp:", timestamp)
        print("Function name:", func.__name__)
        print("Arguments:", args)
        print("Keyword arguments:", kwargs)

        start_time = time.perf_counter()

        try:
            result = func(*args, **kwargs)

            print("Return value:", result)

            return result

        except Exception as e:
            print("Exception:", repr(e))
            raise

        finally:
            end_time = time.perf_counter()

            print("Execution time:", end_time - start_time, "seconds")
            print("==================================")

    return wrapper


@logger
def greet(name):
    time.sleep(1)
    return f"Hello {name}"


@logger
def printer(size):
    time.sleep(1)
    return f"Size {size}"


@logger
def add(a, b):
    return a + b


greet("swaroopa")
printer("swaroopa")
result = add(10, 20)

print("Final result:", result)
