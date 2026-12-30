## Ember Quest Build & Test Instructions (Verified Against Current Artifact)

### Prerequisites Verified
- Host: Ubuntu 22.04+ / Debian 12+ / Fedora 38+ / Arch (current)
- QEMU 7.0+ with KVM acceleration
- 4GB RAM, 2 vCPUs minimum for test VM
- Network: NAT or bridged (no external egress required)

### 1. Source Acquisition
```bash
git clone https://github.com/cios-kernel/cios.git cios-kernel
cd cios-kernel
git checkout main  # or designated test branch
GIT_SHA=$(git rev-parse HEAD)
echo "Testing commit: $GIT_SHA"
```

### 2. Build (CIOS freestanding C11, no libc)
```bash
mkdir -p build && cd build
cmake .. -DCMAKE_BUILD_TYPE=Debug \
    -DCMAKE_C_COMPILER=clang \
    -DCMAKE_C_FLAGS="-ffreestanding -nostdlib -mno-red-zone -mcmodel=kernel"
make -j$(nproc)
```

### 3. Artifact Verification (MANDATORY - record in tracking sheet)
```bash
sha256sum kernel.elf > ../test-results/$GH_HANDLE/artifacts.sha256
sha256sum initrd.tar >> ../test-results/$GH_HANDLE/artifacts.sha256
cat ../test-results/$GH_HANDLE/artifacts.sha256
```
**Expected artifact classes** (verify presence):
- `kernel.elf` - ELF64 kernel binary (text+data+bss ~2-4MB)
- `initrd.tar` - Initial ramdisk (tar archive, ~512KB-2MB)
- `build/compile_commands.json` - For clangd/LSP
- `build/kernel.map` - Linker map for symbol addresses

### 4. QEMU Boot Test (Baseline)
```bash
timeout 60 qemu-system-x86_64 \
    -kernel kernel.elf \
    -initrd initrd.tar \
    -nographic -no-reboot \
    -m 512M -smp 2 \
    -netdev user,id=net0 -device virtio-net-pci,netdev=net0 \
    -monitor none -serial stdio \
    2>&1 | tee ../test-results/$GH_HANDLE/boot-baseline.log
```
**Success criteria**: Reaches userspace init prompt within 30s, no triple fault.

### 5. Test Scenarios (Run 2+ per tester-criteria.md)

#### Scenario A: Boot Stress (50 cold, 20 warm)
```bash
for i in {1..50}; do
    timeout 30 qemu-system-x86_64 -kernel kernel.elf -initrd initrd.tar \
        -nographic -no-reboot -m 512M -monitor none -serial stdio \
        2>&1 | grep -q "init prompt" && echo "BOOT $i: PASS" || echo "BOOT $i: FAIL"
done | tee ../test-results/$GH_HANDLE/boot-stress.log
```

#### Scenario B: Memory Pressure
```bash
# Requires kernel built with CONFIG_MEM_STRESS_TEST=y
timeout 120 qemu-system-x86_64 -kernel kernel.elf -initrd initrd.tar \
    -nographic -no-reboot -m 256M -monitor none -serial stdio \
    -append "mem_stress=1" \
    2>&1 | tee ../test-results/$GH_HANDLE/mem-pressure.log
```

#### Scenario C: Scheduler Fairness
```bash
timeout 120 qemu-system-x86_64 -kernel kernel.elf -initrd initrd.tar \
    -nographic -no-reboot -m 512M -smp 4 -monitor none -serial stdio \
    -append "sched_test=fairness threads=100" \
    2>&1 | tee ../test-results/$GH_HANDLE/sched-fairness.log
```

#### Scenario D: FS Integrity (Power Loss)
```bash
# Uses ramfs/tarfs; simulate power loss via QEMU monitor
cat > /tmp/fs-test.exp <<'EOF'
spawn qemu-system-x86_64 -kernel kernel.elf -initrd initrd.tar -nographic -m 512M -monitor telnet:127.0.0.1:4444,server,nowait -serial stdio
expect "init prompt"
send "fs_stress_test\r"
expect "stress running"
send_user "Sending system_powerdown via monitor\r"
exec telnet 127.0.0.1 4444 <<< "system_powerdown"
expect eof
EOF
expect /tmp/fs-test.exp 2>&1 | tee ../test-results/$GH_HANDLE/fs-integrity.log
```

#### Scenario E: Network Reliability
```bash
# Requires virtio-net + loopback test
timeout 180 qemu-system-x86
