# https://leetcode.com/problems/number-of-islands/
from collections import deque
from typing import List

DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))


# ============================================================================
# SOLUTION 1: BFS WITH VISITED MATRIX (YOUR APPROACH)
# ============================================================================
class Solution1:
    def numIslands(self, grid: List[List[str]]) -> int:
        """
        Time Complexity: O(m * n) - each cell is enqueued at most once
        Space Complexity: O(m * n) for visited; the queue needs O(min(m, n))

        Idea: every unvisited land cell starts a new island.
        BFS then marks the whole island so it is not counted again.
        """
        rows, cols = len(grid), len(grid[0])
        visited = [[False] * cols for _ in range(rows)]
        queue = deque()
        islands = 0

        for i in range(rows):
            for j in range(cols):
                if grid[i][j] == "0" or visited[i][j]:
                    continue

                islands += 1
                visited[i][j] = True          # mark when enqueuing
                queue.append((i, j))

                while queue:
                    r, c = queue.popleft()
                    for dr, dc in DIRECTIONS:
                        nr, nc = r + dr, c + dc
                        if (0 <= nr < rows and 0 <= nc < cols
                                and grid[nr][nc] == "1" and not visited[nr][nc]):
                            visited[nr][nc] = True
                            queue.append((nr, nc))
        return islands


# ============================================================================
# SOLUTION 2: RECURSIVE DFS, SINK THE ISLAND (SHORTEST)
# ============================================================================
class Solution2:
    def numIslands(self, grid: List[List[str]]) -> int:
        """
        Time Complexity: O(m * n)
        Space Complexity: O(m * n) recursion stack in the worst case

        Turns visited land into water, so no visited matrix is needed.
        NOTE: modifies the input. Large islands can exceed Python's
        default recursion limit (about 1000).
        """
        rows, cols = len(grid), len(grid[0])

        def sink(r, c):
            if not (0 <= r < rows and 0 <= c < cols) or grid[r][c] != "1":
                return
            grid[r][c] = "0"
            for dr, dc in DIRECTIONS:
                sink(r + dr, c + dc)

        islands = 0
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == "1":
                    islands += 1
                    sink(r, c)
        return islands


# ============================================================================
# SOLUTION 3: ITERATIVE DFS (NO RECURSION LIMIT)
# ============================================================================
class Solution3:
    def numIslands(self, grid: List[List[str]]) -> int:
        """
        Time Complexity: O(m * n)
        Space Complexity: O(m * n) explicit stack in the worst case

        Same as BFS, but a stack (LIFO) replaces the queue (FIFO).
        NOTE: modifies the input.
        """
        rows, cols = len(grid), len(grid[0])
        islands = 0

        for i in range(rows):
            for j in range(cols):
                if grid[i][j] != "1":
                    continue

                islands += 1
                grid[i][j] = "0"
                stack = [(i, j)]

                while stack:
                    r, c = stack.pop()
                    for dr, dc in DIRECTIONS:
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "1":
                            grid[nr][nc] = "0"
                            stack.append((nr, nc))
        return islands


# ============================================================================
# SOLUTION 4: UNION-FIND (DISJOINT SET)
# ============================================================================
class Solution4:
    def numIslands(self, grid: List[List[str]]) -> int:
        """
        Time Complexity: O(m * n * alpha(m * n)), practically O(m * n)
        Space Complexity: O(m * n) for parent and size arrays

        Start by counting every land cell as its own island.
        Each successful union of two neighbors reduces the count by 1.
        """
        rows, cols = len(grid), len(grid[0])
        parent = list(range(rows * cols))
        size = [1] * (rows * cols)
        islands = 0

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]   # path halving
                x = parent[x]
            return x

        for r in range(rows):
            for c in range(cols):
                if grid[r][c] != "1":
                    continue
                islands += 1

                # Only look up and left: those cells are already counted
                for nr, nc in ((r - 1, c), (r, c - 1)):
                    if nr >= 0 and nc >= 0 and grid[nr][nc] == "1":
                        a, b = find(r * cols + c), find(nr * cols + nc)
                        if a != b:
                            if size[a] < size[b]:
                                a, b = b, a
                            parent[b] = a       # union by size
                            size[a] += size[b]
                            islands -= 1
        return islands


"""
COMPREHENSIVE ANALYSIS:

1. **PROBLEM UNDERSTANDING**:
   - "1" is land, "0" is water (strings, not integers)
   - An island is land connected horizontally or vertically (not diagonally)
   - The task is counting connected components in an implicit graph
   - Cells are nodes, adjacent land cells share an edge

2. **APPROACH COMPARISON**:

   **Solution 1 (BFS + visited)**:
   ✅ Correct logic
   ✅ Input stays unchanged
   ✅ No recursion limit issues
   ❌ Extra O(m * n) visited matrix

   **Solution 2 (Recursive DFS)**:
   ✅ Shortest and easiest to write
   ❌ Modifies input
   ❌ Can raise RecursionError on large islands

   **Solution 3 (Iterative DFS)**:
   ✅ Safe for large grids
   ✅ No visited matrix
   ❌ Modifies input

   **Solution 4 (Union-Find)**:
   ✅ Handles land being added over time (LeetCode 305)
   ❌ More code than needed for a static grid

3. **NOTES ON YOUR CODE**:
   - The logic is right
   - Add `from collections import deque` to run it outside LeetCode
   - `visited` is a clearer name than `replica`
   - `not replica[nr][nc]` is preferred over `== False`
   - The two inner `if` statements can be combined

4. **KEY BFS DETAIL**:
   - Mark a cell visited when you ADD it to the queue, not when you remove it
   - Otherwise the same cell can be queued more than once
   - You did this correctly

5. **TIME COMPLEXITY ANALYSIS**:
   - The outer loops check every cell: O(m * n)
   - Each land cell is processed once and checks 4 neighbors
   - Total: O(m * n)

6. **EDGE CASES**:
   - All water: 0
   - All land: 1
   - Single cell: 0 or 1
   - Diagonal-only land: counted as separate islands
   - Single row or column

7. **INTERVIEW TIPS**:
   - Say "connected components" early
   - Ask whether the input may be modified
   - Implement BFS or DFS; mention Union-Find for the follow-up

8. **COMMON MISTAKES TO AVOID**:
    - Comparing with integer 1 instead of string "1"
    - Forgetting boundary checks (negative indexes wrap around in Python)
    - Including diagonal directions
    - Marking visited only after dequeuing

9. **RELATED PROBLEMS**:
    - 695. Max Area of Island
    - 200 follow-up: 305. Number of Islands II
    - 130. Surrounded Regions
    - 994. Rotting Oranges (multi-source BFS)

RECOMMENDATION: Use Solution 1 if the input must be preserved, otherwise
Solution 3. Your BFS is a good interview answer.
"""