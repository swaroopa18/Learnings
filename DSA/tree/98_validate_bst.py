r"""
LeetCode 98 - Validate Binary Search Tree
------------------------------------------
Given the root of a binary tree, return True if it is a valid binary search
tree (BST):
    - every value in the left subtree is strictly smaller than the node
    - every value in the right subtree is strictly larger than the node
    - both subtrees are also BSTs

Example:
        2
       / \        -> True
      1   3

        5
       / \
      1   6       -> False: 4 is in the right subtree of 5 but is smaller
         / \         than 5
        4   7

The key point: comparing each node with only its two children is not enough.
In the second example 4 < 6 looks fine, but 4 also has to be greater than 5.
Every ancestor limits the allowed values.

Summary
-------
 #  Approach                          Time    Space   Notes
 1  Recursion with bounds             O(n)    O(h)    Short code, can hit Python's recursion limit
 2  Stack with bounds (RECOMMENDED)   O(n)    O(h)    Same idea, no recursion
 3  Inorder traversal                 O(n)    O(h)    Uses the sorted-order property

 (n = number of nodes, h = height of the tree)
"""

from typing import Optional


# Definition for a binary tree node.
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


class SolutionRecursive:
    """
    Approach 1: Recursion with bounds
    -----------------------------------
    Idea:
      - Each node must lie strictly between low and high.
      - Going left, the current value becomes the new high.
      - Going right, the current value becomes the new low.
      - An empty node is valid.

    Walkthrough on the second example:
        5 in (-inf, inf)  ok
        1 in (-inf, 5)    ok
        6 in (5, inf)     ok
        4 in (5, 6)       fails -> False

    Time Complexity:  O(n)
    Space Complexity: O(h) -- recursion depth.

    Things to be aware of:
      - The tree can have up to 10,000 nodes. A skewed tree can exceed
        Python's default recursion limit of 1000 and raise RecursionError.

    Common pitfalls:
      - Checking only parent against child.
      - Using <= in the range check, which would allow duplicates.
      - Using the 32-bit int limits as starting bounds. Node values can be
        equal to them, so use infinity.
    """

    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        def dfs(node, low, high):
            if node is None:
                return True
            if not low < node.val < high:
                return False
            return dfs(node.left, low, node.val) and dfs(node.right, node.val, high)

        return dfs(root, float("-inf"), float("inf"))


class Solution:
    """
    Approach 2 (RECOMMENDED): Stack with bounds
    ---------------------------------------------
    Idea:
      - Same range check as Approach 1.
      - Keep (node, low, high) on our own stack instead of recursing.

    Time Complexity:  O(n)
    Space Complexity: O(h)
    """

    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        stack = [(root, float("-inf"), float("inf"))]

        while stack:
            node, low, high = stack.pop()
            if node is None:
                continue
            if not low < node.val < high:
                return False
            stack.append((node.right, node.val, high))
            stack.append((node.left, low, node.val))
        return True


class SolutionInorder:
    """
    Approach 3: Inorder traversal
    -------------------------------
    Idea:
      - Inorder (left, node, right) visits a valid BST in strictly
        increasing order.
      - Remember the previous value. If the current value is not larger,
        the tree is invalid.

    Walkthrough on the second example:
        visit order: 1, 5, 4 -> 4 is not larger than 5 -> False

    Time Complexity:  O(n)
    Space Complexity: O(h)
    """

    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        stack, node, prev = [], root, float("-inf")

        while stack or node:
            while node:
                stack.append(node)
                node = node.left
            node = stack.pop()
            if node.val <= prev:
                return False
            prev = node.val
            node = node.right
        return True
