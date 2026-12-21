# FastAPI: Beginner Study Notes

## 1. What is FastAPI?
**FastAPI** is a modern, high-performance Python web framework designed for building **REST APIs** (Application Programming Interfaces) quickly and with minimal boilerplate code. 

* **Creator:** Sebastián Ramírez
* **Core Philosophy:** Use standard Python **type hints** (e.g., `name: str`, `age: int`) to automatically validate data, generate API documentation, and speed up development.
* **Performance:** On par with **Node.js** and **Go** (one of the fastest Python frameworks available).

---

## 2. Core Features

### A. Automatic Interactive Documentation
FastAPI automatically generates two live, interactive API documentation pages out of the box—no extra code or external tools (like Postman) required:
* **Swagger UI (`/docs`):** Allows you to view all endpoints and test them directly in your browser.
* **ReDoc (`/redoc`):** Provides clean, readable API reference documentation.

### B. Automatic Data Validation
Powered by **Pydantic**, FastAPI inspects your Python type annotations to validate incoming data:
* If an endpoint expects an integer (`price: float`) and receives text (`"free"`), FastAPI automatically rejects the request and returns a detailed JSON error message before your function runs.

### C. Native Asynchronous Support (`async` / `await`)
* Built on **ASGI** (Asynchronous Server Gateway Interface), allowing FastAPI to handle thousands of concurrent requests efficiently.
* Ideal for I/O-bound tasks like database queries, calling external APIs, or serving Machine Learning models.

### D. Developer Experience & Editor Support
* Full autocomplete, type checking, and error detection in editors like **VS Code** and **PyCharm** because everything relies on standard Python types.

### E. Built-in Dependency Injection
* A clean, reusable system (`Depends`) to share logic across multiple endpoints—such as database sessions, user authentication, or API key validation.

---

## 3. FastAPI Architecture

FastAPI is built as a smart layer on top of two battle-tested Python libraries and runs on an ASGI server:

```text
[ Client / Browser / Mobile App ]
               │
               ▼  (HTTP / JSON Request)
┌──────────────────────────────┐
│  1. Uvicorn (ASGI Server)    │  ◄── Handles network connections & concurrency
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│  2. Starlette (Web Layer)    │  ◄── Routing, Middleware, WebSockets, Responses
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│  3. Pydantic (Data Layer)    │  ◄── Data parsing, type validation, serialization
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│  4. Your FastAPI Code        │  ◄── Business logic & database operations
└──────────────────────────────┘
```

### Component Breakdown
1. **Uvicorn (Server Layer):** An ultra-fast ASGI web server that listens for incoming network traffic and passes requests into your Python app. *(Note: Traditional frameworks like Flask/Django originally used WSGI, which is synchronous).*
2. **Starlette (Web Layer):** A lightweight ASGI toolkit that handles URL routing, HTTP requests/responses, background tasks, and WebSockets.
3. **Pydantic (Data Layer):** Enforces data shapes at runtime using Python type hints, converting JSON into Python objects and vice versa.

### Request Lifecycle (Step-by-Step)
1. **Arrival:** A user sends a `POST /items/` request with JSON data. **Uvicorn** receives it and hands it to **Starlette**.
2. **Routing:** **Starlette** matches the URL path (`/items/`) and HTTP method (`POST`) to your Python function.
3. **Validation:** **Pydantic** checks the incoming JSON against your defined model. Invalid data triggers an immediate `422 Unprocessable Entity` error.
4. **Execution:** Your Python function runs the business logic.
5. **Response:** **Pydantic** and **Starlette** convert your returned Python dictionary/object into a JSON response and send it back to the client.

---

## 4. Quickstart Setup & Code Example

### Installation
Install FastAPI along with its standard dependencies (which include Uvicorn and the FastAPI CLI):

```bash
pip install "fastapi[standard]"
```

### Minimal Example (`main.py`)

```python
from fastapi import FastAPI
from pydantic import BaseModel

# 1. Initialize the FastAPI application
app = FastAPI()

# 2. Define a data model using Pydantic
class Item(BaseModel):
    name: str
    price: float
    in_stock: bool = True  # Optional field with a default value

# 3. GET Endpoint (Read data)
@app.get("/")
async def home():
    return {"message": "Welcome to FastAPI!"}

# 4. Path & Query Parameters Example
@app.get("/items/{item_id}")
async def get_item(item_id: int, discount: bool = False):
    return {"item_id": item_id, "discount_applied": discount}

# 5. POST Endpoint (Create data with automatic validation)
@app.post("/items/")
async def create_item(item: Item):
    return {
        "status": "Created",
        "item_name": item.name,
        "price": item.price
    }
```

### Running the Server
Run the development server with auto-reload enabled:

```bash
fastapi dev main.py
```

* **API Base URL:** `http://127.0.0.1:8000`
* **Interactive Swagger Docs:** `http://127.0.0.1:8000/docs`
* **Alternative ReDoc:** `http://127.0.0.1:8000/redoc`

---

## 5. Key Terminology Cheat Sheet

| Term | Beginner Definition |
| :--- | :--- |
| **Endpoint / Route** | A specific URL path (e.g., `/users`) paired with an HTTP method (`GET`, `POST`, `PUT`, `DELETE`). |
| **ASGI** | *Asynchronous Server Gateway Interface* — modern Python standard allowing servers to handle multiple tasks simultaneously without blocking. |
| **Type Hints** | Python syntax (e.g., `x: int`) indicating expected data types. FastAPI uses these to validate requests. |
| **Pydantic Model** | A Python class inheriting from `BaseModel` used to define the structure and validation rules of JSON request/response bodies. |
| **Serialization** | Converting complex Python objects into a format (like JSON) that can be sent over the internet. |