class Manager:
  def __init__(self,name):
    self.name = name

  def __enter__(self):
    print("Entered")
    return self

  def __exit__(self, ex_type, ex_reason, ex_tr):
    print(f"exceptoio {ex_type}, {ex_reason}, {ex_tr}")
    return False

with Manager('hi') as resource:
  print(resource.name)
  raise ValueError("I am")


from contextlib import contextmanager, asynccontextmanager

@contextmanager
def managed_resource(name: str):
    print(f"Acquiring {name}")
    try:
        # The yielded value is bound to the variable after 'as'
        yield name
    finally:
        # Always wrap cleanup in 'finally' so it runs even if an error occurs
        print(f"Releasing {name}")

# Usage
with managed_resource("File Stream") as res:
    print(f"Reading from {res}")


@asynccontextmanager
def managed_resource(name: str):
    print(f"Acquiring {name}")
    try:
        # The yielded value is bound to the variable after 'as'
        yield name
    finally:
        # Always wrap cleanup in 'finally' so it runs even if an error occurs
        print(f"Releasing {name}")

# Usage
with managed_resource("File Stream") as res:
    print(f"Reading from {res}")