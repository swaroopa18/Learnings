# Requirements:

Imagine a user wants to:
1. Search for a movie.
2. Select a city and theatre.
3. Select a show timing.
4. View available seats.
5. Select seats.
6. Make a payment.
7. Receive a confirmed ticket.
8. Cancel the booking if required.

# Clarifying questions:

1. Can a theatre have multiple screens, and can each screen have multiple shows?
2. Can the same physical seat be booked independently for different shows?
3. Can users book multiple seats in one booking?
4. Should we temporarily hold seats before payment?
5. How long should the seat hold last?
6. How should we handle simultaneous booking requests for the same seat?
7. What are the cancellation and refund rules?
8. Can two users try booking the same seat simultaneously?
9. Should seats be temporarily locked while a user completes payment?
10. Can a movie have multiple languages or formats (2D, 3D, IMAX)?

# Relationship:
Q. Think about this scenario:

PVR Screen 1 shows Movie A today, but tomorrow Movie A is no longer playing.
Does the movie actually belong to the theatre, or does it belong to a particular Show?

Theater
   |
   | 1:N
   v
Screen
   |
   | 1:N
   v
Seat

Movie ------ Show ------ Screen
               |
               |
          ShowSeat
               |
               |
             Seat

Seat:
             
AVAILABLE
    |
    v
LOCKED
    |
    | Payment successful
    v
BOOKED

LOCKED
    |
    | Payment failed / timeout
    v
AVAILABLE

Questions:
1. Would you use Python's threading.Lock() here? Why or why not?
2. How would you ensure only one user can reserve A1?
3. How would you automatically release a seat if payment isn't completed within 5 minutes?

- threading.Lock() works between threads sharing the same process memory.
- Different application servers have separate memory spaces.
- Therefore, an in-memory lock cannot coordinate requests across multiple servers.
- "Standard in-memory locks—like Python's threading.Lock—won't work here because these requests are hitting different servers and separate processes, meaning they don't share the same memory space. Local locks only synchronize threads within a single process.
To solve this across multiple instances or microservices, we need a distributed lock, such as Redis. By setting a unique key in Redis with an expiration time (SET key value NX EX), we can enforce mutual exclusion across all servers. If another service tries to book the same seat simultaneously, the lock acquisition fails, and we can immediately return a conflict error or prompt them to retry."

3. Next challenge: Reservation expiration
Now let's consider this scenario:
1. User A acquires the Redis lock.
2. User A starts payment.
3. Payment takes 6 minutes.
4. Redis lock expires after 5 minutes.
5. User B acquires the lock and starts booking.
6. User A's payment also succeeds.

"This is a classic edge case where a distributed lock alone isn't enough because you shouldn't hold a Redis lock across slow external network calls like payment gateways.

To prevent double-booking here, we use a two-layer defense:

Fencing Tokens + Database State Machine (Primary Source of Truth): Instead of holding a Redis lock during payment, we use the lock only for a few milliseconds to transition the seat's status in the database from AVAILABLE to RESERVED (with a reserved_until timestamp and user_id = User A).

Conditional Finalization: When User A's payment succeeds at minute 6, the webhook tries to update the seat to BOOKED only if status == 'RESERVED' and user_id == 'User A'. Because User B already took over the reservation at minute 5, User A's database update affects 0 rows. We detect that conflict and automatically trigger a refund for User A."

-------------



