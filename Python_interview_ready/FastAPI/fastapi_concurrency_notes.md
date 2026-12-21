# How FastAPI Handles Requests Behind the Scenes

**Source:** [How FastAPI Handles Requests Behind the Scenes](https://www.youtube.com/watch?v=tGD3653BrZ8) by Code Collider

---

## 1. Core Architecture (Uvicorn + FastAPI)

When you run a FastAPI application using an ASGI server like **Uvicorn**, it starts a **single main thread** containing an **Event Loop**. How FastAPI executes an incoming request depends on two factors:
1. Whether the path operation function is defined with `async def` or standard `def`.
2. Whether the I/O operations inside the function are **non-blocking** (`await`-compatible) or **blocking** (synchronous).

---

## 2. Three Execution Scenarios

Assume **two simultaneous requests** (`Req 1` and `Req 2`) hit an endpoint that prints `"Hello"`, waits 5 seconds, and prints `"Bye"`.

| Scenario | Function Definition | I/O Type | Execution Model | Total Time (2 Reqs) | Console Output Order |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | `async def` | Blocking (`time.sleep(5)`) | **Sequential** (Blocks Event Loop) | ~10s | `Hello (1)` → `Bye (1)` → `Hello (2)` → `Bye (2)` |
| **2** | `async def` | Non-blocking (`await asyncio.sleep(5)`) | **Concurrent** (Single Thread) | ~5s | `Hello (1)` → `Hello (2)` → `Bye (1)` → `Bye (2)` |
| **3** | `def` | Blocking (`time.sleep(5)`) | **Parallel** (Thread Pool) | ~5s | `Hello (1)` → `Hello (2)` → `Bye (1)` → `Bye (2)` |

---

## 3. Deep Dive: Under the Hood

### Scenario 1: `async def` + Blocking I/O (The Anti-Pattern)
```python
@app.get("/blocking-async")
async def blocking_async():
    print("Hello")
    time.sleep(5)  # Synchronous / Blocking call
    print("Bye")
```
* **What happens:** FastAPI runs all `async def` endpoints directly on the **main thread's event loop**.
* **Why it fails:** Because `time.sleep(5)` is synchronous and cannot be `await`ed, it freezes the entire main thread. The event loop cannot switch tasks, meaning `Req 2` cannot even begin until `Req 1` finishes completely.

### Scenario 2: `async def` + Non-Blocking I/O
```python
@app.get("/non-blocking-async")
async def non_blocking_async():
    print("Hello")
    await asyncio.sleep(5)  # Asynchronous / Non-blocking call
    print("Bye")
```
* **What happens:** `Req 1` starts on the main event loop and prints `"Hello"`.
* **Cooperative Multitasking:** When execution reaches `await asyncio.sleep(5)`, the coroutine pauses and **yields control back to the event loop**.
* **Interleaving:** While `Req 1` waits on the timer, the event loop picks up `Req 2`, prints `"Hello"`, and pauses `Req 2` at its `await`. Once the 5-second timers complete, the event loop resumes both coroutines to print `"Bye"`.

### Scenario 3: Standard `def` + Blocking I/O
```python
@app.get("/sync-def")
def sync_def():
    print("Hello")
    time.sleep(5)  # Synchronous / Blocking call
    print("Bye")
```
* **What happens:** When FastAPI sees a standard `def` endpoint, it assumes the code inside might perform blocking I/O.
* **Thread Pool Offloading:** Instead of running it on the main event loop, FastAPI automatically dispatches the function to an **external worker thread pool** (managed via Starlette/AnyIO).
* **Parallel Execution:** `Req 1` and `Req 2` run on separate worker threads simultaneously, leaving the main event loop completely unblocked.

---

## 4. Best Practices Cheat Sheet

* **Use `async def` when:**
  * You are calling libraries that natively support `async`/`await` (e.g., `httpx`, `asyncpg`, `Motor`, `SQLAlchemy` async sessions, `asyncio.sleep`).
* **Use standard `def` when:**
  * You are using traditional synchronous/blocking libraries (e.g., `requests`, standard `psycopg2`, `boto3`, file I/O, or `time.sleep`).
* **Never do this:**
  * Do **not** call blocking synchronous code directly inside an `async def` route. If you must call a blocking function inside an `async def` route, wrap it with `await asyncio.to_thread(blocking_func)` or `await run_in_threadpool(blocking_func)`.