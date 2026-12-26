#!/usr/bin/env python3
"""CTF-1 byte/patch dataset builder (CIOS + public corpora)."""
import json
def main():
    manifest = {"bytes": 0, "sources": [], "splits": {}}
    with open("/root/cios/state/neuralese/ctf-dataset-manifest.json", "w") as f:
        json.dump(manifest, f)
    print("manifest written (placeholder counts)")
if __name__ == "__main__":
    main()
