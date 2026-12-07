class Inode:
    def __init__(self, name, is_dir=False):
        self.name = name
        self.is_dir = is_dir
        self.children = {}

class VFS:
    def __init__(self):
        self.root = Inode("", True)

    def add_path(self, path, is_dir=False):
        components = path.strip('/').split('/')
        current = self.root
        for comp in components:
            if comp in current.children:
                current = current.children[comp]
            else:
                new_node = Inode(comp, is_dir)
                current.children[comp] = new_node
                current = new_node
        if current.is_dir == is_dir:
            return current
        else:
            raise ValueError("Duplicate final component")

    def find(self, path):
        components = path.strip('/').split('/')
        current = self.root
        for comp in components:
            if comp in current.children:
                current = current.children[comp]
            else:
                return None
        return current

    def list_dir(self, path):
        node = self.find(path)
        if node is None or not node.is_dir:
            raise ValueError("Path is a file or missing")
        return sorted(node.children.keys())

# Self-contained module for testing
if __name__ == "__main__":
    vfs = VFS()
    vfs.add_path("/etc/hosts")
    assert vfs.find("/etc/hosts").name == "hosts"
    assert vfs.find("/nope") is None
    assert vfs.list_dir("/") == ["etc"]
    try:
        vfs.add_path("/etc/hosts")
    except ValueError as e:
        assert str(e) == "Duplicate final component"
    try:
        vfs.list_dir("/etc/hosts")
    except ValueError as e:
        assert str(e) == "Path is a file or missing"
    print("PASS")
