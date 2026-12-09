def check_dangling_refs(patch, files):
    removes = patch.get("remove", [])
    adds = patch.get("add_imports", [])
    replace_refs = patch.get("replace_refs", False)
    for fname, content in files.items():
        for sym in removes:
            if sym in content and not replace_refs:
                if not any("RealTangle" in a for a in adds):
                    return False
    return True
