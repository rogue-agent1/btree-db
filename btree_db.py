#!/usr/bin/env python3
"""btree_db - B+Tree based key-value database."""
import sys,json,os
class BPlusNode:
    def __init__(s,leaf=True):s.keys=[];s.children=[];s.leaf=leaf;s.next=None
class BPlusTree:
    def __init__(s,order=4):s.root=BPlusNode();s.order=order
    def search(s,key):
        node=s.root
        while not node.leaf:
            i=0
            while i<len(node.keys) and key>=node.keys[i]:i+=1
            node=node.children[i]
        for i,k in enumerate(node.keys):
            if k==key:return node.children[i]
        return None
    def insert(s,key,val):
        node=s.root;path=[]
        while not node.leaf:
            i=0
            while i<len(node.keys) and key>=node.keys[i]:i+=1
            path.append((node,i));node=node.children[i] if i<len(node.children) else node.children[-1]
        i=0
        while i<len(node.keys) and key>node.keys[i]:i+=1
        if i<len(node.keys) and node.keys[i]==key:node.children[i]=val;return
        node.keys.insert(i,key);node.children.insert(i,val)
        if len(node.keys)>=s.order:s._split_leaf(node,path)
    def _split_leaf(s,node,path):
        mid=len(node.keys)//2;new=BPlusNode()
        new.keys=node.keys[mid:];new.children=node.children[mid:]
        new.next=node.next;node.next=new
        node.keys=node.keys[:mid];node.children=node.children[:mid]
        up_key=new.keys[0]
        if not path:
            root=BPlusNode(False);root.keys=[up_key];root.children=[node,new];s.root=root
        else:
            parent,idx=path[-1];parent.keys.insert(idx,up_key);parent.children.insert(idx+1,new)
    def range_query(s,lo,hi):
        node=s.root
        while not node.leaf:
            i=0
            while i<len(node.keys) and lo>=node.keys[i]:i+=1
            node=node.children[i] if i<len(node.children) else node.children[-1]
        results=[]
        while node:
            for i,k in enumerate(node.keys):
                if lo<=k<=hi:results.append((k,node.children[i]))
                elif k>hi:return results
            node=node.next
        return results
if __name__=="__main__":
    tree=BPlusTree(4)
    for i in[10,20,5,15,25,30,3,7,12,17,22,27]:tree.insert(i,f"val_{i}")
    print("Search:");
    for k in[5,15,25,99]:print(f"  {k}: {tree.search(k)}")
    print(f"Range [10,25]: {tree.range_query(10,25)}")
