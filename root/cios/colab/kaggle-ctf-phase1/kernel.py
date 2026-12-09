import os
def dry_run(slice_bytes=1024*1024):
    data = os.urandom(slice_bytes)
    model = lambda x: x[:200]
    out = model(data)
    assert len(out) == 200
    return True
if __name__ == "__main__":
    dry_run()
