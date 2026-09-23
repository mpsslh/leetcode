/**
 * Definition for a binary tree node.
 * public class TreeNode {
 *     public int val;
 *     public TreeNode left;
 *     public TreeNode right;
 *     public TreeNode(int val=0, TreeNode left=null, TreeNode right=null) {
 *         this.val = val;
 *         this.left = left;
 *         this.right = right;
 *     }
 * }
 */
public class Solution {
    public int MaxDepth(TreeNode root) {
        //traversal 
        //how to track depth?
        if(root is null){
            return 0;
        }

        int maxDepth = 0;

        Stack<TreeNode> stack = new();
        Stack<int> depthStack = new();

        stack.Push(root);
        depthStack.Push(1);
        while(stack.Count > 0){
            var depth = depthStack.Pop();
            var node = stack.Pop();
 
            if(node is not null){
                stack.Push(node.left);
                stack.Push(node.right);

                maxDepth = Math.Max(maxDepth, depth);
                depth++;

                depthStack.Push(depth);
                depthStack.Push(depth);
            }
        }

        return maxDepth;
    }
}