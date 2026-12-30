## Ember Quest Tester Criteria

### Mandatory Requirements
- **Platform**: Linux (x86_64/aarch64/riscv64) or macOS (Apple Silicon/Intel)
- **Toolchain**: GCC 11+ or Clang 13+, CMake 3.20+, Python 3.10+
- **Kernel**: CIOS kernel builds and boots in QEMU (verified via `make qemu`)
- **Time commitment**: 4-6 hours over 2 weeks for full test cycle
- **Communication**: GitHub account for issue/PR reporting

### Technical Competencies (must demonstrate 3+)
- Freestanding C11 development (no libc, no stdlib)
- Memory management: page allocator, slab, vm_map
- Interrupt handling: IDT, APIC, timer, keyboard
- Scheduler: runqueue, priority, preemption, affinity
- Filesystem: VFS, ramfs, tarfs, ext2 read path
- Network stack: virtio-net, TCP/IP minimal
- Userspace: ELF loader, syscall ABI, initrd

### Test Scenarios (each tester picks 2+)
1. **Boot stress**: 50 cold boots, 20 warm reboots, measure init variance
2. **Memory pressure**: alloc/free loops, fragmentation, OOM paths
3. **Scheduler fairness**: 100 threads, priority inversion, CPU hotplug
4. **FS integrity**: power-loss simulation, fsck, concurrent create/unlink
5. **Net reliability**: packet loss, reorder, MTU edge cases, throughput
6. **Syscall fuzz**: 10k random syscalls, bad pointers, privilege checks

### Deliverables per Tester
- Signed opt-in form (GitHub issue comment)
- Test log: `test-results/<github-handle>/<scenario>.log`
- Artifact checksums: `sha256sum kernel.elf initrd.tar`
- Regression report: pass/fail vs baseline (CIOS main branch)
- Signed-off-by trailer on any fix PRs

### Disqualifiers
- No mainnet, real wallets, live trading, or external API keys
- No binary blobs; all code must build from source
- No modifications to PaperGuard, margin, correlation, live-switch guards
- No firewall bypass; propose-only canary mode enforced

### Verification Checklist (CIOS maintainer use)
- [ ] Criteria published in tracker issue
- [ ] Opt-in script validates environment
- [ ] Tracking sheet columns match deliverables
- [ ] Build/test instructions reproduce on clean VM
- [ ] Zero external dependencies in test harness

---
*Document version: 2026-12-29. Paper/testnet only. No secrets.*

