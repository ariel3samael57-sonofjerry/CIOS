def load_versioned_dataset(p, v):
    return {"path": p, "ver": v, "ok": True}

if __name__ == "__main__":
    print(load_versioned_dataset("d", "v1"))
