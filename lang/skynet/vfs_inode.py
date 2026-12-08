import sys
class Inode:
    def __init__(self,name,is_dir=False):
        self.name=name
        self.is_dir=is_dir
        self.children={}
class VFS:
    def __init__(self):
        self.root=Inode("",True)
    def add_path(self,path,is_dir=False):
        if not path or path=="/":return self.root
        parts=[p for p in path.split("/") if p]
        node=self.root
        for i,p in enumerate(parts):
            last=i==len(parts)-1
            if p in node.children:
                if last:raise ValueError
                node=node.children[p]
            else:
                node.children[p]=Inode(p,is_dir or not last)
                node=node.children[p]
        return node
    def find(self,path):
        if not path or path=="/":return self.root
        node=self.root
        for p in [p for p in path.split("/") if p]:
            if p not in node.children:return None
            node=node.children[p]
        return node
    def list_dir(self,path):
        node=self.find(path)
        if node is None or not node.is_dir:raise ValueError
        return sorted(node.children.keys())
if __name__=="__main__":
    v=VFS()
    v.add_path("/etc/hosts")
    assert v.find("/etc/hosts").name=="hosts"
    assert v.find("/nope") is None
    assert v.list_dir("/")==["etc"]
    try:v.add_path("/etc/hosts");assert False
    except ValueError:pass
    try:v.list_dir("/etc/hosts");assert False
    except ValueError:pass
    print("PASS")
