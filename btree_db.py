#!/usr/bin/env python3
"""In-memory B-tree. Zero dependencies."""
import sys

class BTreeNode:
    def __init__(self, leaf=True):
        self.keys = []
        self.values = []
        self.children = []
        self.leaf = leaf

class BTree:
    def __init__(self, t=3):
        self.root = BTreeNode()
        self.t = t

    def search(self, key, node=None):
        node = node or self.root
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1
        if i < len(node.keys) and key == node.keys[i]:
            return node.values[i]
        if node.leaf:
            return None
        return self.search(key, node.children[i])

    def insert(self, key, value):
        root = self.root
        if len(root.keys) == 2*self.t - 1:
            new_root = BTreeNode(leaf=False)
            new_root.children.append(self.root)
            self._split(new_root, 0)
            self.root = new_root
        self._insert_non_full(self.root, key, value)

    def _insert_non_full(self, node, key, value):
        i = len(node.keys) - 1
        if node.leaf:
            while i >= 0 and key < node.keys[i]:
                i -= 1
            if i >= 0 and node.keys[i] == key:
                node.values[i] = value; return
            node.keys.insert(i+1, key)
            node.values.insert(i+1, value)
        else:
            while i >= 0 and key < node.keys[i]:
                i -= 1
            if i >= 0 and node.keys[i] == key:
                node.values[i] = value; return
            i += 1
            if len(node.children[i].keys) == 2*self.t - 1:
                self._split(node, i)
                if key > node.keys[i]:
                    i += 1
            self._insert_non_full(node.children[i], key, value)

    def _split(self, parent, i):
        t = self.t
        child = parent.children[i]
        new = BTreeNode(leaf=child.leaf)
        parent.keys.insert(i, child.keys[t-1])
        parent.values.insert(i, child.values[t-1])
        parent.children.insert(i+1, new)
        new.keys = child.keys[t:]
        new.values = child.values[t:]
        child.keys = child.keys[:t-1]
        child.values = child.values[:t-1]
        if not child.leaf:
            new.children = child.children[t:]
            child.children = child.children[:t]

    def inorder(self, node=None):
        node = node or self.root
        result = []
        for i in range(len(node.keys)):
            if not node.leaf:
                result.extend(self.inorder(node.children[i]))
            result.append((node.keys[i], node.values[i]))
        if not node.leaf and node.children:
            result.extend(self.inorder(node.children[-1]))
        return result

    def __len__(self):
        return len(self.inorder())

if __name__ == "__main__":
    bt = BTree(t=3)
    for i in range(20):
        bt.insert(i, f"val_{i}")
    print(f"Size: {len(bt)}")
    print(f"Search 10: {bt.search(10)}")
    print(f"Search 99: {bt.search(99)}")
