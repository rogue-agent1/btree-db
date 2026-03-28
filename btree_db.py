#!/usr/bin/env python3
"""btree_db - B-tree implementation for database indexing."""
import argparse, json

class BTreeNode:
    def __init__(self, t, leaf=True):
        self.t = t; self.leaf = leaf; self.keys = []; self.children = []; self.values = []

class BTree:
    def __init__(self, t=3):
        self.t = t; self.root = BTreeNode(t)

    def search(self, key, node=None):
        node = node or self.root
        i = 0
        while i < len(node.keys) and key > node.keys[i]: i += 1
        if i < len(node.keys) and key == node.keys[i]: return node.values[i]
        if node.leaf: return None
        return self.search(key, node.children[i])

    def insert(self, key, value):
        root = self.root
        if len(root.keys) == 2 * self.t - 1:
            new_root = BTreeNode(self.t, False)
            new_root.children.append(self.root)
            self._split(new_root, 0)
            self.root = new_root
        self._insert_nonfull(self.root, key, value)

    def _insert_nonfull(self, node, key, value):
        i = len(node.keys) - 1
        if node.leaf:
            while i >= 0 and key < node.keys[i]: i -= 1
            if i >= 0 and node.keys[i] == key:
                node.values[i] = value; return
            node.keys.insert(i + 1, key); node.values.insert(i + 1, value)
        else:
            while i >= 0 and key < node.keys[i]: i -= 1
            i += 1
            if len(node.children[i].keys) == 2 * self.t - 1:
                self._split(node, i)
                if key > node.keys[i]: i += 1
            self._insert_nonfull(node.children[i], key, value)

    def _split(self, parent, i):
        t = self.t; child = parent.children[i]
        new = BTreeNode(t, child.leaf)
        parent.keys.insert(i, child.keys[t-1])
        parent.values.insert(i, child.values[t-1])
        parent.children.insert(i + 1, new)
        new.keys = child.keys[t:]; new.values = child.values[t:]
        child.keys = child.keys[:t-1]; child.values = child.values[:t-1]
        if not child.leaf:
            new.children = child.children[t:]; child.children = child.children[:t]

    def inorder(self, node=None):
        node = node or self.root
        result = []
        for i in range(len(node.keys)):
            if not node.leaf: result.extend(self.inorder(node.children[i]))
            result.append((node.keys[i], node.values[i]))
        if not node.leaf and node.children:
            result.extend(self.inorder(node.children[-1]))
        return result

def main():
    p = argparse.ArgumentParser(description="B-tree database")
    p.add_argument("cmd", choices=["demo", "bench"])
    p.add_argument("-t", "--order", type=int, default=3)
    p.add_argument("-n", "--count", type=int, default=100)
    args = p.parse_args()
    tree = BTree(args.order)
    import time, random
    if args.cmd == "demo":
        for i in [10, 20, 5, 6, 12, 30, 7, 17]:
            tree.insert(i, f"val_{i}")
        print("In-order traversal:")
        for k, v in tree.inorder(): print(f"  {k}: {v}")
        print(f"\nSearch 6: {tree.search(6)}")
        print(f"Search 99: {tree.search(99)}")
    elif args.cmd == "bench":
        keys = list(range(args.count)); random.shuffle(keys)
        t0 = time.perf_counter()
        for k in keys: tree.insert(k, f"v{k}")
        t1 = time.perf_counter()
        hits = sum(1 for k in keys if tree.search(k) is not None)
        t2 = time.perf_counter()
        print(f"Insert {args.count}: {(t1-t0)*1000:.2f}ms")
        print(f"Search {args.count}: {(t2-t1)*1000:.2f}ms ({hits} hits)")

if __name__ == "__main__":
    main()
