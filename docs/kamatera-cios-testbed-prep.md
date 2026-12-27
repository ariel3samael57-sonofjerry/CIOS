## Kamatera CIOS Testbed Prep

Inventory Kamatera nodes: Myst, AIOZ, BOINC, overflow lanes. Verify no KVM (Dec 17). Use LXC container with QEMU TCG.

Preservation checklist:
1. Backup mnemonic, keystore, wallet data.
2. Snapshot node data directories.
3. Verify checksums before cleanup.

Disk cleanup:
1. Identify non-node files consuming space.
2. Free space to below 80% usage.
3. Document freed space evidence.
