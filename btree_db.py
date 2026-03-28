#!/usr/bin/env python3
"""B-tree implementation for database indexing."""
import sys
class BTreeNode:
    def __init__(self,leaf=True):
        self.keys=[];self.children=[];self.leaf=leaf
class BTree:
    def __init__(self,t=3):
        self.root=BTreeNode();self.t=t
    def search(self,k,node=None):
        node=node or self.root;i=0
        while i<len(node.keys) and k>node.keys[i]: i+=1
        if i<len(node.keys) and k==node.keys[i]: return True
        if node.leaf: return False
        return self.search(k,node.children[i])
    def insert(self,k):
        r=self.root
        if len(r.keys)==2*self.t-1:
            s=BTreeNode(leaf=False);s.children=[r]
            self._split(s,0);self.root=s
        self._insert_nonfull(self.root,k)
    def _split(self,parent,i):
        t=self.t;y=parent.children[i];z=BTreeNode(leaf=y.leaf)
        parent.keys.insert(i,y.keys[t-1])
        parent.children.insert(i+1,z)
        z.keys=y.keys[t:];y.keys=y.keys[:t-1]
        if not y.leaf: z.children=y.children[t:];y.children=y.children[:t]
    def _insert_nonfull(self,node,k):
        i=len(node.keys)-1
        if node.leaf:
            node.keys.append(None)
            while i>=0 and k<node.keys[i]: node.keys[i+1]=node.keys[i];i-=1
            node.keys[i+1]=k
        else:
            while i>=0 and k<node.keys[i]: i-=1
            i+=1
            if len(node.children[i].keys)==2*self.t-1:
                self._split(node,i)
                if k>node.keys[i]: i+=1
            self._insert_nonfull(node.children[i],k)
    def inorder(self,node=None):
        node=node or self.root;result=[]
        for i in range(len(node.keys)):
            if not node.leaf: result.extend(self.inorder(node.children[i]))
            result.append(node.keys[i])
        if not node.leaf: result.extend(self.inorder(node.children[-1]))
        return result
def main():
    bt=BTree(t=3)
    keys=[10,20,5,6,12,30,7,17,3,1,25,15,8,22,28]
    for k in keys: bt.insert(k)
    print(f"Inserted: {keys}")
    print(f"Inorder:  {bt.inorder()}")
    print(f"Root keys: {bt.root.keys}")
    for k in [12,99,1]: print(f"  search({k}): {bt.search(k)}")
if __name__=="__main__": main()
