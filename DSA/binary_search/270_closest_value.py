
from typing import Optional

class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


class Solution:
    def closestValue(self, root: Optional[TreeNode], target: float) -> int:
        closest = root.val
        while root:
            current_diff = abs(target-root.val)
            closest_diff = abs(target-closest)

            if(current_diff<closest_diff):
                closest = root.val
            elif current_diff == closest_diff:
                closest = min(root.val, closest)

            if target < root.val:
               root = root.left 
            elif target > root.val:
                root = root.right
            else:
                return root.val
                
        return closest

# Construct the BST
root = TreeNode(4)
root.left = TreeNode(2)
root.right = TreeNode(5)
root.left.left = TreeNode(1)
root.left.right = TreeNode(3)

target = 3.714286

sol = Solution()
print(sol.closestValue(root, target))

# Expected output: 4
