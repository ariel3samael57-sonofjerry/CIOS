"""Basic dataset loader stub (ENGRES)."""

def load_dataset(path: str):
    """Stub loader using stdlib only."""
    with open(path, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        print(load_dataset(sys.argv[1]))
