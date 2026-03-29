from btree_db import BTree
bt = BTree(t=2)
for i in range(20):
    bt.insert(i, f"v{i}")
assert bt.search(10) == "v10"
assert bt.search(99) is None
assert len(bt) == 20
bt.insert(10, "updated")
assert bt.search(10) == "updated"
print("B-tree tests passed")