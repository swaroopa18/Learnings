r"""
LeetCode 235 - Lowest Common Ancestor of a Binary Search Tree
--------------------------------------------------------------
Given a binary search tree (BST) and two of its nodes p and q, return their
lowest common ancestor (LCA). The LCA is the deepest node that has both p and
q in its subtree. A node counts as a descendant of itself.

Example (p = 2, q = 8):
            6
         /     \
        2       8          2 is in the left side of 6 and 8 is in the right
       / \     / \         side, so the paths split at 6 -> answer 6
      0   4   7   9
         / \
        3   5

Same tree, p = 2, q = 4:
    4 is below 2, and a node is its own descendant -> answer 2

The key point: in a BST, everything on the left of a node is smaller and
everything on the right is larger. So the values alone tell you which way to
go. While p and q are both on the same side, move to that side. The first
node where they are NOT on the same side is the LCA. That covers two cases:
    - p and q are on different sides of the node
    - the node is p or q itself

Summary
-------
 #  Approach                        Time    Space   Notes
 1  Recursion (BST property)        O(h)    O(h)    Short code, can hit Python's recursion limit
 2  Iteration (RECOMMENDED)         O(h)    O(1)    Same idea, no stack
 3  Compare root-to-node paths      O(h)    O(h)    Easy to picture, more code
 4  DFS for any binary tree         O(n)    O(h)    Ignores the BST property (LeetCode 236)

 (n = number of nodes, h = height of the tree: about log n if balanced,
  up to n if skewed)
"""

from typing import Optional


# Definition for a binary tree node.
class TreeNode:
    def __init__(self, x):
        self.val = x
        self.left = None
        self.right = None


class SolutionRecursive:
    """
    Approach 1: Recursion (follow the BST property)
    -------------------------------------------------
    Idea:
      - If both values are smaller than root.val, the LCA is on the left.
      - If both values are larger than root.val, the LCA is on the right.
      - Otherwise the paths to p and q split here (or root is one of them),
        so root is the answer.

    Walkthrough with p = 3, q = 5:
        at 6: both smaller -> go left
        at 2: both larger  -> go right
        at 4: 3 < 4 < 5    -> split, answer 4

    Time Complexity:  O(h) -- one node per level.
    Space Complexity: O(h) -- recursion depth.

    Things to be aware of:
      - The tree can have up to 100,000 nodes. A skewed tree can exceed
        Python's default recursion limit of 1000 and raise RecursionError.

    Common pitfalls:
      - Assuming p.val < q.val. The checks above work in either order.
      - Using <= or >=, which walks past a node that is p or q itself.
    """

    def lowestCommonAncestor(
        self, root: "TreeNode", p: "TreeNode", q: "TreeNode"
    ) -> "TreeNode":
        if root is None:
            return root
        if p.val < root.val and q.val < root.val:
            return self.lowestCommonAncestor(root.left, p, q)
        if p.val > root.val and q.val > root.val:
            return self.lowestCommonAncestor(root.right, p, q)
        return root


class Solution:
    """
    Approach 2 (RECOMMENDED): Iteration
    -------------------------------------
    Idea:
      - Same three cases as Approach 1.
      - Each call only moves to one child and does nothing afterwards, so a
        loop with a single pointer can replace the recursion.

    Walkthrough with p = 2, q = 4:
        node 6: both smaller -> node = 2
        node 2: p is this node, not strictly on one side -> answer 2

    Time Complexity:  O(h)
    Space Complexity: O(1)
    """

    def lowestCommonAncestor(
        self, root: "TreeNode", p: "TreeNode", q: "TreeNode"
    ) -> "TreeNode":
        node = root
        while node:
            if p.val < node.val and q.val < node.val:
                node = node.left
            elif p.val > node.val and q.val > node.val:
                node = node.right
            else:
                return node
        return None


class SolutionPaths:
    """
    Approach 3: Compare root-to-node paths
    ----------------------------------------
    Idea:
      - Record the path from root to p and from root to q, using the BST
        property to walk down.
      - Compare the paths from the start. The last node they share is the
        LCA.

    Walkthrough with p = 3, q = 7:
        path to 3: 6, 2, 4, 3
        path to 7: 6, 8, 7
        last shared node -> 6

    Time Complexity:  O(h)
    Space Complexity: O(h) -- the two lists.

    Common pitfalls:
      - This assumes p and q exist in the tree (guaranteed here).
    """

    def lowestCommonAncestor(
        self, root: "TreeNode", p: "TreeNode", q: "TreeNode"
    ) -> "TreeNode":
        def path_to(target):
            path, node = [], root
            while node:
                path.append(node)
                if target.val < node.val:
                    node = node.left
                elif target.val > node.val:
                    node = node.right
                else:
                    break
            return path

        lca = None
        for a, b in zip(path_to(p), path_to(q)):
            if a is not b:
                break
            lca = a
        return lca


class SolutionGeneralTree:
    """
    Approach 4: DFS that works on any binary tree
    -----------------------------------------------
    Idea:
      - Search both sides for p and q.
      - If a node is p or q, return it.
      - If the left and right searches both return something, this node is
        the LCA. Otherwise pass up whichever result is not empty.

    Time Complexity:  O(n) -- may visit every node.
    Space Complexity: O(h) -- recursion depth.

    Things to be aware of:
      - Slower than Approaches 1-3 on a BST. Use it when the tree is not a
        BST.
      - p and q must be the actual node objects from the tree, because the
        check uses `is`.
      - Same recursion limit risk as Approach 1.
    """

    def lowestCommonAncestor(
        self, root: Optional["TreeNode"], p: "TreeNode", q: "TreeNode"
    ) -> Optional["TreeNode"]:
        if root is None or root is p or root is q:
            return root
        left = self.lowestCommonAncestor(root.left, p, q)
        right = self.lowestCommonAncestor(root.right, p, q)
        if left and right:
            return root
        return left or right
