```python
# python default always share a memory
# Python creates the defaultdict object once, when the function is defined.
- Default arguments are always evaluated once.
- Mutable objects can retain changes across function calls.
- Immutable objects cannot be modified in place, so reassignment doesn't change the stored default object.
from collections import defaultdict

def add(x, items=defaultdict(list)):
    items[x].append(x)
    return items

print(dict(add(1)))
print(dict(add(2)))

# {1: [1]}
# {1: [1], 2: [2]}
```

```python
1. Default arguments are evaluated once when a function is defined.
2. Closures resolve free variables when the function executes, not when it's created.

funcs = [lambda i=i: i for i in range(3)]
print([f() for f in funcs])
#[2,2,2]

# It is late binding in closures: each lambda captures the variable i, not its value, and by the time you call them the loop has finished with i = 2. Your i=i fix works because a default is evaluated at definition time, which freezes the current value.

func = []
for i in range(3):
  func.append(lambda i=i: i)

print(i)

for f in func:
  print(f.__defaults__)
  print(f())
```

```python
# - a shallow copy doesn't mean you "cannot modify directly". b is a new outer list, so b[0] = 99 only rebinds b's slot. The inner list is the same object in both, so mutating it shows up in a. The senior phrasing is: shallow copy duplicates the container, not the elements. Use copy.deepcopy when you need full isolation, and know it costs more and handles cycles via a memo dict.
a = [1, 2, [3, 4]]
b = a.copy()
b[2].append(5)
b[0] = 99
print(a)
```

```python
Execution flow:
# 1. next(g) call chesinappudu yield 1 execute avutundi. 1 print avutundi, generator pause avutundi.
# 2. g.send("hi") call chesinappudu "hi" paused yield expression ki pampistundi.
# 3. Aa "hi" value x ki assign avutundi.
# 4. print("got", x) execute avutundi → got hi.
# 5. Next yield 2 execute avutundi → 2 caller ki return avutundi.
def gen():
    x = yield 1
    print("got", x)
    yield 2

g = gen()
print(next(g))
print(g.send("hi"))
```

```python
# Output: [20, 21, 22]

# Why: Inside the generator expression, range(3) is bound when gen is defined, but x is looked up dynamically in the enclosing scope when list(gen) actually runs. Because x was reassigned to 20 before iteration began, 20 is used.
x = 10
gen = (x + i for i in range(3))
x = 20

print(list(gen))
```

