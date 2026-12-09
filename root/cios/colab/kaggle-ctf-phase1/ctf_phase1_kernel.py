import os
def dry_run(slice_bytes):
    if len(slice_bytes) > 1000000:
        slice_bytes = slice_bytes[:1000000]
    model = lambda x: x  # BLT-lite forward stub for CPU
    return model(slice_bytes)
if __name__ == "__main__":
    data = os.urandom(1000000)
    out = dry_run(data)
    assert len(out) == 1000000
    print("CPU dry-run passed")
