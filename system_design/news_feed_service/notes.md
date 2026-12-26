
# Services
1. Post service
2. Follow service
3. Feedservice: Unlike other services it is read heavy service
    problems:


**Question:** Why do we store each follow relationship as its own row (`PK` + `SK`) in DynamoDB instead of putting all of Alice's follows inside a single array?

**Answer:** Putting everything in one array hits DynamoDB's **400 KB item size limit**, prevents you from flipping the relationship with a **GSI** to find followers, and forces you to read or rewrite the **entire list** just to check, add, or remove one follow. Using one row per relationship (`PK + SK`) scales infinitely, supports instant single-item lookups/deletes, prevents duplicates, and lets a GSI index the reverse lookup automatically.

**Question:** How does cursor pagination work when building a feed on the fly by fetching followed accounts and querying the Post Service?

**Answer:** You use the **oldest post's `timestamp + postId`** from the current page as the `nextCursor` (e.g., `09:50_p3`). On the next request, the Feed Service asks the Post Service for the latest `limit` posts **strictly older than that cursor** from each followed account, merges and sorts them newest-first, and returns the top `limit`—preventing duplicates or skipped posts even when new posts arrive.

**Question:** Why choose DynamoDB over PostgreSQL for a high-scale Feed and Follow Service when PostgreSQL is simpler to model?

**Answer:** Because a Feed and Follow Service has **fixed, known access patterns** (follow, unfollow, list following/followers, fetch inbox) and **massive write volume** (fan-out to inboxes). DynamoDB automatically **horizontally shards** data without manual database sharding, delivers predictable single-digit millisecond key-based lookups, removes connection-pooling headaches with serverless HTTP/IAM access, and provides native **DynamoDB Streams** to trigger async fan-out workers—trading away PostgreSQL's flexible `JOIN`s and ad-hoc querying, which you don't typically need on the hot feed path.


# Glossary
*   **PK (Partition Key):** Groups all items belonging to the same user together (like a folder labeled `Alice`).
*   **SK (Sort Key):** Lets you store **multiple rows** under the same `PK` without overwriting them—one row per relationship (`Bob`, `Charlie`, etc.).
*   **Unique Pair (`PK + SK`):** DynamoDB checks the combination together, which prevents duplicate follows automatically and lets you look up or delete a single relationship directly.
*   **Base Table Query:** Optimized for the forward direction—*"Who does Alice follow?"*
*   **GSI (Global Secondary Index):** An automatic second copy of the data with the keys flipped (`GSI1PK = SK`, `GSI1SK = PK`) so you can query the **reverse relationship**—*"Who follows Bob?"*—without scanning the whole table.