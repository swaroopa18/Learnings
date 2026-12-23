r"""
LeetCode 236 - Lowest Common Ancestor of a Binary Tree
-------------------------------------------------------
Given a binary tree and two of its nodes p and q, return their lowest common
ancestor (LCA): the deepest node that has both p and q in its subtree. A node
counts as a descendant of itself.

Example (p = 5, q = 1):
            3
         /     \
        5       1          5 is on the left of 3 and 1 is on the right,
       / \     / \         so the answer is 3
      6   2   0   8
         / \
        7   4

Same tree, p = 5, q = 4:
    4 is below 5, and a node is its own descendant -> answer 5

The key point: this is NOT a search tree, so the values do not tell you which
way to go. You may have to search both sides and combine what comes back.

Summary
-------
 #  Approach                              Time    Space   Notes
 1  Recursion (search both sides)         O(n)    O(h)    Shortest code, can hit Python's recursion limit
 2  Parent pointers (RECOMMENDED)         O(n)    O(n)    No recursion, safe on deep trees
 3  Compare root-to-node paths            O(n)    O(h)    Easy to picture, no recursion

 (n = number of nodes, h = height of the tree)
"""


# Definition for a binary tree node.
class TreeNode:
    def __init__(self, x):
        self.val = x
        self.left = None
        self.right = None


class SolutionRecursive:
    """
    Approach 1: Recursion (search both sides)
    -------------------------------------------
    Idea:
      - Each call reports what it found in its subtree: p, q, their LCA,
        or None.
      - If root is empty, or is p or q, return root.
      - Search the left and right sides.
      - If one side found nothing, pass up the other side's result.
      - If both sides found something, p and q are split here, so root is
        the LCA.

    Walkthrough with p = 5, q = 1:
        at 3: left call reaches 5 and returns it
              right call reaches 1 and returns it
              both sides non-empty -> answer 3

    Why it is fine to stop at p or q:
      - If the other node is below it, this node is the LCA. Nothing else in
        the tree will report a find, so it is passed all the way up. This
        relies on both p and q existing in the tree (guaranteed here).

    Time Complexity:  O(n) -- each node is visited at most once.
    Space Complexity: O(h) -- recursion depth.

    Things to be aware of:
      - The tree can have up to 100,000 nodes. A skewed tree can exceed
        Python's default recursion limit of 1000 and raise RecursionError.
      - Matching by value works because all values are unique.
    """

    def lowestCommonAncestor(
        self, root: "TreeNode", p: "TreeNode", q: "TreeNode"
    ) -> "TreeNode":
        if root is None or p.val == root.val or q.val == root.val:
            return root

        left = self.lowestCommonAncestor(root.left, p, q)
        right = self.lowestCommonAncestor(root.right, p, q)

        if left is None:
            return right
        if right is None:
            return left
        return root


class Solution:
    """
    Approach 2 (RECOMMENDED): Parent pointers
    -------------------------------------------
    Idea:
      - Walk the tree with a stack, recording each node's parent, until both
        p and q have been seen.
      - Collect p and all of its ancestors in a set.
      - Move up from q. The first node that is in the set is the LCA.

    Walkthrough with p = 5, q = 4:
        ancestors of 5: {5, 3}
        from 4: 4 (no), 2 (no), 5 (yes) -> answer 5

    Time Complexity:  O(n)
    Space Complexity: O(n) -- the parent map and the set.
    """

    def lowestCommonAncestor(
        self, root: "TreeNode", p: "TreeNode", q: "TreeNode"
    ) -> "TreeNode":
        parent = {root: None}
        stack = [root]

        while p not in parent or q not in parent:
            node = stack.pop()
            for child in (node.left, node.right):
                if child:
                    parent[child] = node
                    stack.append(child)

        ancestors = set()
        while p:
            ancestors.add(p)
            p = parent[p]

        while q not in ancestors:
            q = parent[q]
        return q


class SolutionPaths:
    """
    Approach 3: Compare root-to-node paths
    ----------------------------------------
    Idea:
      - Find the path from root to p and from root to q with an iterative
        DFS. The stack is kept equal to the current path.
      - Compare the two paths from the start. The last node they share is
        the LCA.

    Walkthrough with p = 7, q = 8:
        path to 7: 3, 5, 2, 7
        path to 8: 3, 1, 8
        last shared node -> 3

    Time Complexity:  O(n) -- two searches.
    Space Complexity: O(h) -- the stack and the paths.
    """

    def lowestCommonAncestor(
        self, root: "TreeNode", p: "TreeNode", q: "TreeNode"
    ) -> "TreeNode":
        def path_to(target):
            stack = [(root, False)]
            path = []
            while stack:
                node, done = stack.pop()
                if done:
                    path.pop()
                    continue
                path.append(node)
                if node is target:
                    return path
                stack.append((node, True))
                for child in (node.right, node.left):
                    if child:
                        stack.append((child, False))
            return path

        lca = None
        for a, b in zip(path_to(p), path_to(q)):
            if a is not b:
                break
            lca = a
        return lca
