2. Why Defining __eq__ Breaks set and dict Lookups
```python
class Point:
    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Point):
            return NotImplemented
        return (self.x, self.y) == (other.x, other.y)

p1 = Point(2, 3)
p2 = Point(2, 3)

print(p1 == p2)      # True  (Value equality via __eq__)
print(p1 is p2)      # False (Still two separate instances in memory)
print(p1 == (2, 3))  # False (Gracefully handles incompatible types)

```

When you define __eq__ without defining __hash__, Python automatically sets __hash__ = None on your class, making instances unhashable (TypeError: unhashable type).
# The Hash Invariant Rule
1. If a == b is True, then hash(a) == hash(b) MUST also be True.
2. Default class behavior: Without __eq__, both == and hash() are derived from the object's memory address (id()), so the invariant holds automatically.
3. After adding __eq__: Two distinct instances (p1 and p2) can now be equal (p1 == p2), yet their default memory-based hashes would differ. If Python allowed this, placing p1 in a set and checking p2 in my_set would look in the wrong hash bucket and falsely report False. To prevent silent data corruption, Python disables hashing whenever __eq__ is overridden.