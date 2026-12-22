# https://leetcode.com/problems/max-area-of-island/
from collections import deque
from typing import List

DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))


# ============================================================================
# SOLUTION 1: BFS WITH VISITED MATRIX (YOUR APPROACH)
# ============================================================================
class Solution1:
    def maxAreaOfIsland(self, grid: List[List[int]]) -> int:
        """
        Time Complexity: O(m * n) - each cell is enqueued at most once
        Space Complexity: O(m * n) for visited; the queue needs O(min(m, n))
        """
        rows, cols = len(grid), len(grid[0])
        visited = [[False] * cols for _ in range(rows)]
        queue = deque()
        max_area = 0

        for i in range(rows):
            for j in range(cols):
                if grid[i][j] == 0 or visited[i][j]:
                    continue

                visited[i][j] = True          # mark when enqueuing
                queue.append((i, j))
                area = 0

                while queue:
                    r, c = queue.popleft()
                    area += 1                 # count when processing
                    for dr, dc in DIRECTIONS:
                        nr, nc = r + dr, c + dc
                        if (0 <= nr < rows and 0 <= nc < cols
                                and grid[nr][nc] == 1 and not visited[nr][nc]):
                            visited[nr][nc] = True
                            queue.append((nr, nc))

                max_area = max(max_area, area)
        return max_area


# ============================================================================
# SOLUTION 2: RECURSIVE DFS (SHORTEST)
# ============================================================================
class Solution2:
    def maxAreaOfIsland(self, grid: List[List[int]]) -> int:
        """
        Time Complexity: O(m * n)
        Space Complexity: O(m * n) recursion stack in the worst case

        Each call returns the size of the land it sinks.
        NOTE: modifies the input. Very large islands can exceed Python's
        default recursion limit.
        """
        rows, cols = len(grid), len(grid[0])

        def area(r, c):
            if not (0 <= r < rows and 0 <= c < cols) or grid[r][c] != 1:
                return 0
            grid[r][c] = 0
            return 1 + sum(area(r + dr, c + dc) for dr, dc in DIRECTIONS)

        return max(area(r, c) for r in range(rows) for c in range(cols))


# ============================================================================
# SOLUTION 3: ITERATIVE DFS (NO RECURSION LIMIT)
# ============================================================================
class Solution3:
    def maxAreaOfIsland(self, grid: List[List[int]]) -> int:
        """
        Time Complexity: O(m * n)
        Space Complexity: O(m * n) explicit stack in the worst case

        NOTE: modifies the input.
        """
        rows, cols = len(grid), len(grid[0])
        max_area = 0

        for i in range(rows):
            for j in range(cols):
                if grid[i][j] != 1:
                    continue

                grid[i][j] = 0
                stack = [(i, j)]
                area = 0

                while stack:
                    r, c = stack.pop()
                    area += 1
                    for dr, dc in DIRECTIONS:
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1:
                            grid[nr][nc] = 0
                            stack.append((nr, nc))

                max_area = max(max_area, area)
        return max_area


# ============================================================================
# SOLUTION 4: UNION-FIND (DISJOINT SET)
# ============================================================================
class Solution4:
    def maxAreaOfIsland(self, grid: List[List[int]]) -> int:
        """
        Time Complexity: O(m * n * alpha(m * n)), practically O(m * n)
        Space Complexity: O(m * n)

        The size array used for balancing also gives each island's area.
        """
        rows, cols = len(grid), len(grid[0])
        parent = list(range(rows * cols))
        size = [1] * (rows * cols)
        max_area = 0

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]   # path halving
                x = parent[x]
            return x

        for r in range(rows):
            for c in range(cols):
                if grid[r][c] != 1:
                    continue
                max_area = max(max_area, 1)

                # Only look up and left: already processed
                for nr, nc in ((r - 1, c), (r, c - 1)):
                    if nr >= 0 and nc >= 0 and grid[nr][nc] == 1:
                        a, b = find(r * cols + c), find(nr * cols + nc)
                        if a != b:
                            if size[a] < size[b]:
                                a, b = b, a
                            parent[b] = a
                            size[a] += size[b]
                            max_area = max(max_area, size[a])
        return max_area


"""
COMPREHENSIVE ANALYSIS:

1. **PROBLEM UNDERSTANDING**:
   - 1 is land, 0 is water (integers here, strings in Number of Islands)
   - Area = number of cells in an island
   - Return the largest area, or 0 if there is no land
   - Connections are horizontal and vertical only

2. **APPROACH COMPARISON**:

   **Solution 1 (BFS + visited)**:
   ✅ Input stays unchanged
   ✅ No recursion limit issues
   ❌ Extra visited matrix

   **Solution 2 (Recursive DFS)**:
   ✅ Very short, area comes from return values
   ❌ Modifies input, recursion depth risk

   **Solution 3 (Iterative DFS)**:
   ✅ No recursion, no visited matrix
   ❌ Modifies input

   **Solution 4 (Union-Find)**:
   ✅ Useful if land is added over time
   ❌ More code than needed here

3. **NOTES ON YOUR CODE**:
   - The logic is right
   - `islands` is never used, so remove it
   - Counting on popleft() removes the need for `area + 1`

4. **TIME COMPLEXITY ANALYSIS**:
   - Scan every cell once, process each land cell once
   - Each land cell checks 4 neighbors
   - Total: O(m * n)

5. **EDGE CASES**:
   - All water: 0
   - All land: m * n
   - Single land cell: 1
   - Diagonal cells are separate islands

6. **INTERVIEW TIPS**:
   - Present it as Number of Islands plus a size counter
   - Ask whether the input may be modified

7. **COMMON MISTAKES TO AVOID**:
   - Comparing with "1" instead of integer 1
   - Forgetting to count the starting cell
   - Not resetting `area` for each new island
   - Marking visited only after dequeuing

8. **RELATED PROBLEMS**:
   - 200. Number of Islands
   - 463. Island Perimeter
   - 695 follow-up: 827. Making A Large Island

RECOMMENDATION: Use Solution 1 if the input must be preserved, otherwise
Solution 3.
"""
