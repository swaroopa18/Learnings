Here are your notes organized into a clean, interview-ready Q&A format, incorporating all the concepts we covered (including how Question 3 handles both automatic release and the 6-minute late payment edge case).

---

### Q1. Would you use Python's `threading.Lock()` here? Why or why not?

**Core Takeaways:**

* `threading.Lock()` only works between threads sharing the **same process memory**.
* Different application servers and worker processes have **separate memory spaces**.
* Therefore, an in-memory lock cannot coordinate requests across multiple servers.

**Interview Answer:**

> "Standard in-memory locks—like Python's `threading.Lock`—won't work here because incoming requests hit different servers and separate worker processes, meaning they don't share the same memory space. Local locks only synchronize threads within a single process, so two servers could still book the same seat simultaneously."

---

### Q2. How would you ensure only one user can reserve seat A1?

**Core Takeaways:**

* Use a **distributed lock** (such as Redis) shared across all application servers.
* Acquire the lock atomically with a short TTL (`SET key value NX EX`) to prevent deadlocks if a server crashes.
* Hold the lock only long enough to update the database state (`AVAILABLE` $\rightarrow$ `RESERVED` with `user_id` and `expires_at`), then release it immediately.

**Interview Answer:**

> "To coordinate across multiple instances or microservices, we use a **distributed lock** in Redis. By setting a unique key per seat with an atomic check and expiration (`SET lock:seat:A1 <token> NX EX 5`), we enforce mutual exclusion across all servers.
> Instead of holding that lock during the entire checkout, we hold it for just a few milliseconds to transition the seat in the database from `AVAILABLE` to `RESERVED` for User A with a 5-minute `expires_at` timestamp, and then immediately release the Redis lock. If another server tries to reserve A1 concurrently, lock acquisition fails and we return a conflict error."

---

### Q3. How would you automatically release a seat if payment isn't completed within 5 minutes? (And what if User A pays late at minute 6 while User B reserves at minute 5?)

**Core Takeaways:**

* **Lazy Expiration:** The database query treats any `RESERVED` row where `expires_at < NOW()` the same as `AVAILABLE`, allowing User B to take over immediately at minute 5 without waiting for a cleanup job.
* **Background Cleanup (for UI):** A periodic cron job or delayed worker flips expired `RESERVED` rows back to `AVAILABLE` so the seat map stays visually accurate.
* **Ownership Check (Fencing / Conditional Update):** When User A's late payment webhook arrives at minute 6, the database only updates to `BOOKED` if `reserved_by == 'User A'`. Since User B now owns it, 0 rows update and User A is automatically refunded.

**Interview Answer:**

> "We handle expiration using a combination of **lazy expiration** and a **database state machine**—and we never hold a Redis lock across slow external payment calls.
> 1. **Automatic Release (Lazy + Background):** When User A reserves the seat, we store `status = 'RESERVED'`, `reserved_by = 'User A'`, and `expires_at = now + 5 mins`. After 5 minutes, User B can immediately take over the seat because our reservation `UPDATE` query treats any expired `RESERVED` row (`expires_at < NOW()`) the same as `AVAILABLE`. Alongside this, a lightweight background cron job runs periodically to reset expired rows back to `AVAILABLE` so the frontend seat map stays updated.
> 2. **Preventing Double-Booking on Late Payment:** If User A's payment finishes late at minute 6 after User B already took over at minute 5, our payment webhook runs a conditional update: `UPDATE seats SET status = 'BOOKED' WHERE seat_id = 'A1' AND status = 'RESERVED' AND reserved_by = 'User A'`. Because User B is now the owner, the query affects `0 rows`. We catch that conflict and automatically trigger a refund for User A."
> 
>