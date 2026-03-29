#!/usr/bin/env python3
"""btree_db - B-tree backed key-value database."""
import argparse, bisect

class BTreeNode:
    def __init__(self,leaf=True):
        self.keys=[];self.values=[];self.children=[];self.leaf=leaf

class BTree:
    def __init__(self,order=4):
        self.root=BTreeNode();self.order=order;self.size=0
    def get(self,key,node=None):
        node=node or self.root
        i=bisect.bisect_left(node.keys,key)
        if i<len(node.keys) and node.keys[i]==key: return node.values[i]
        if node.leaf: return None
        return self.get(key,node.children[i])
    def put(self,key,value):
        r=self.root
        if len(r.keys)==2*self.order-1:
            s=BTreeNode(leaf=False);s.children=[r];self._split(s,0);self.root=s
        self._insert_nonfull(self.root,key,value)
    def _insert_nonfull(self,node,key,value):
        i=bisect.bisect_left(node.keys,key)
        if i<len(node.keys) and node.keys[i]==key: node.values[i]=value;return
        if node.leaf:
            node.keys.insert(i,key);node.values.insert(i,value);self.size+=1
        else:
            if len(node.children[i].keys)==2*self.order-1: self._split(node,i);i=bisect.bisect_left(node.keys,key)
            self._insert_nonfull(node.children[i],key,value)
    def _split(self,parent,i):
        t=self.order;child=parent.children[i];new=BTreeNode(leaf=child.leaf)
        parent.keys.insert(i,child.keys[t-1]);parent.values.insert(i,child.values[t-1])
        parent.children.insert(i+1,new)
        new.keys=child.keys[t:];new.values=child.values[t:]
        child.keys=child.keys[:t-1];child.values=child.values[:t-1]
        if not child.leaf: new.children=child.children[t:];child.children=child.children[:t]
    def range_query(self,lo,hi):
        results=[];self._range(self.root,lo,hi,results);return results
    def _range(self,node,lo,hi,results):
        i=bisect.bisect_left(node.keys,lo)
        while i<len(node.keys) and node.keys[i]<=hi:
            if not node.leaf: self._range(node.children[i],lo,hi,results)
            if lo<=node.keys[i]<=hi: results.append((node.keys[i],node.values[i]))
            i+=1
        if not node.leaf and i<len(node.children): self._range(node.children[i],lo,hi,results)
    def height(self,node=None):
        node=node or self.root
        if node.leaf: return 0
        return 1+self.height(node.children[0])

def main():
    p=argparse.ArgumentParser(description="B-tree database")
    p.add_argument("-n",type=int,default=100);p.add_argument("--order",type=int,default=4)
    args=p.parse_args()
    db=BTree(args.order)
    import random;random.seed(42)
    keys=random.sample(range(args.n*10),args.n)
    for k in keys: db.put(k,f"val_{k}")
    print(f"B-Tree: order={args.order}, {db.size} keys, height={db.height()}")
    for k in keys[:5]: print(f"  get({k}) = {db.get(k)}")
    lo,hi=keys[0],keys[0]+50
    rng=db.range_query(lo,hi)
    print(f"\n  range({lo},{hi}): {len(rng)} results")
    for k,v in rng[:5]: print(f"    {k}: {v}")

if __name__=="__main__":
    main()
