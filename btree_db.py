#!/usr/bin/env python3
"""btree_db - B-tree with insert, search, delete, range queries."""
import sys, argparse, json

class BTreeNode:
    def __init__(self, t, leaf=True):
        self.t = t
        self.leaf = leaf
        self.keys = []
        self.values = []
        self.children = []

class BTree:
    def __init__(self, t=3):
        self.t = t
        self.root = BTreeNode(t)

    def search(self, node, key):
        i = 0
        while i < len(node.keys) and key > node.keys[i]:
            i += 1
        if i < len(node.keys) and key == node.keys[i]:
            return node.values[i]
        if node.leaf:
            return None
        return self.search(node.children[i], key)

    def insert(self, key, value):
        root = self.root
        if len(root.keys) == 2 * self.t - 1:
            new_root = BTreeNode(self.t, False)
            new_root.children.append(self.root)
            self._split_child(new_root, 0)
            self.root = new_root
        self._insert_nonfull(self.root, key, value)

    def _split_child(self, parent, i):
        t = self.t
        child = parent.children[i]
        new = BTreeNode(t, child.leaf)
        mid = t - 1
        parent.keys.insert(i, child.keys[mid])
        parent.values.insert(i, child.values[mid])
        parent.children.insert(i + 1, new)
        new.keys = child.keys[mid+1:]
        new.values = child.values[mid+1:]
        child.keys = child.keys[:mid]
        child.values = child.values[:mid]
        if not child.leaf:
            new.children = child.children[mid+1:]
            child.children = child.children[:mid+1]

    def _insert_nonfull(self, node, key, value):
        i = len(node.keys) - 1
        if node.leaf:
            while i >= 0 and key < node.keys[i]:
                i -= 1
            if i >= 0 and node.keys[i] == key:
                node.values[i] = value
                return
            node.keys.insert(i + 1, key)
            node.values.insert(i + 1, value)
        else:
            while i >= 0 and key < node.keys[i]:
                i -= 1
            if i >= 0 and node.keys[i] == key:
                node.values[i] = value
                return
            i += 1
            if len(node.children[i].keys) == 2 * self.t - 1:
                self._split_child(node, i)
                if key > node.keys[i]:
                    i += 1
            self._insert_nonfull(node.children[i], key, value)

    def range_query(self, lo, hi):
        results = []
        self._range(self.root, lo, hi, results)
        return results

    def _range(self, node, lo, hi, results):
        i = 0
        while i < len(node.keys) and node.keys[i] < lo:
            if not node.leaf:
                self._range(node.children[i], lo, hi, results)
            i += 1
        while i < len(node.keys) and node.keys[i] <= hi:
            if not node.leaf:
                self._range(node.children[i], lo, hi, results)
            results.append((node.keys[i], node.values[i]))
            i += 1
        if not node.leaf and i < len(node.children):
            self._range(node.children[i], lo, hi, results)

    def all_items(self):
        items = []
        self._inorder(self.root, items)
        return items

    def _inorder(self, node, items):
        for i in range(len(node.keys)):
            if not node.leaf:
                self._inorder(node.children[i], items)
            items.append((node.keys[i], node.values[i]))
        if not node.leaf and node.children:
            self._inorder(node.children[-1], items)

    def stats(self):
        count, depth = [0], [0]
        def walk(n, d):
            count[0] += len(n.keys)
            depth[0] = max(depth[0], d)
            for c in n.children:
                walk(c, d + 1)
        walk(self.root, 0)
        return {"keys": count[0], "depth": depth[0]}

def main():
    p = argparse.ArgumentParser(description="B-tree database")
    p.add_argument("-t", "--order", type=int, default=3)
    p.add_argument("--demo", action="store_true")
    args = p.parse_args()
    if args.demo:
        tree = BTree(args.order)
        for i in range(100):
            tree.insert(i, f"val_{i}")
        print(f"Stats: {tree.stats()}")
        print(f"Search 42: {tree.search(tree.root, 42)}")
        print(f"Range [10,20]: {tree.range_query(10, 20)}")
    else:
        tree = BTree(args.order)
        print("B-tree REPL (insert K V | search K | range LO HI | stats | quit)")
        while True:
            try:
                line = input("> ").strip().split()
            except EOFError:
                break
            if not line: continue
            cmd = line[0]
            if cmd == "quit": break
            elif cmd == "insert" and len(line) >= 3:
                tree.insert(int(line[1]), " ".join(line[2:]))
            elif cmd == "search" and len(line) >= 2:
                print(tree.search(tree.root, int(line[1])))
            elif cmd == "range" and len(line) >= 3:
                for k, v in tree.range_query(int(line[1]), int(line[2])):
                    print(f"  {k}: {v}")
            elif cmd == "stats":
                print(tree.stats())

if __name__ == "__main__":
    main()
