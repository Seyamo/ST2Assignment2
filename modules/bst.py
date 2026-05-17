# Binary search tree for Phase 2. inorder/preorder/postorder return value
# lists (easier to test than node objects); the visualiser walks the tree
# itself for positions.

from __future__ import annotations


class BSTNode:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


class BST:
    def __init__(self):
        self.root = None

    def insert(self, value):
        def _insert(node, value):
            if not node:
                return BSTNode(value)
            if value < node.value:
                node.left = _insert(node.left, value)
            elif value > node.value:
                node.right = _insert(node.right, value)
            # equal -> ignore duplicates
            return node
        self.root = _insert(self.root, value)

    def inorder(self):
        result = []

        def _walk(node):
            if node:
                _walk(node.left)
                result.append(node.value)
                _walk(node.right)
        _walk(self.root)
        return result

    def preorder(self):
        result = []

        def _walk(node):
            if node:
                result.append(node.value)
                _walk(node.left)
                _walk(node.right)
        _walk(self.root)
        return result

    def postorder(self):
        result = []

        def _walk(node):
            if node:
                _walk(node.left)
                _walk(node.right)
                result.append(node.value)
        _walk(self.root)
        return result

    def search(self, value):
        # return the path taken too, so the screen can highlight it
        path = []
        node = self.root
        while node is not None:
            path.append(node.value)
            if value == node.value:
                return True, path
            node = node.left if value < node.value else node.right
        return False, path

    def delete(self, value):
        def _min_node(node):
            while node.left is not None:
                node = node.left
            return node

        def _delete(node, value):
            if node is None:
                return None
            if value < node.value:
                node.left = _delete(node.left, value)
            elif value > node.value:
                node.right = _delete(node.right, value)
            else:
                # 0 or 1 child: splice the existing child up
                if node.left is None:
                    return node.right
                if node.right is None:
                    return node.left
                # 2 children: copy in-order successor then delete it
                succ = _min_node(node.right)
                node.value = succ.value
                node.right = _delete(node.right, succ.value)
            return node

        self.root = _delete(self.root, value)

    def __repr__(self):
        return f"BST(inorder={self.inorder()})"
