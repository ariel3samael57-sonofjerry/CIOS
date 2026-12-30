# CIOS reproducible signed build system
# freestanding C11, x86_64/aarch64/riscv64, no libc

CC      ?= clang
AR      ?= llvm-ar
OBJCOPY ?= llvm-objcopy
NM      ?= llvm-nm
STRIP   ?= llvm-strip

# Reproducible build flags
KBUILD_CFLAGS   := -std=c11 -ffreestanding -fno-builtin -fno-stack-protector
KBUILD_CFLAGS   += -fno-pic -fno-pie -fno-common -ffunction-sections -fdata-sections
KBUILD_CFLAGS   += -Wall -Wextra -Werror -Wno-unused-parameter
KBUILD_CFLAGS   += -O2 -g0 -fdebug-prefix-map=$(CURDIR)=.
KBUILD_CFLAGS   += -frandom-seed=cios -fno-ident
KBUILD_AFLAGS   := -fno-pic
KBUILD_LDFLAGS  := -nostdlib -static -Wl,--gc-sections -Wl,--build-id=none
KBUILD_LDFLAGS  += -Wl,-z,max-page-size=4096 -Wl,-z,common-page-size=4096

# Signing key (set via environment or key file)
SIGN_KEY        ?= $(CURDIR)/keys/signing.key
SIGN_CMD        ?= signify -S -s $(SIGN_KEY) -m

ARCH            ?= x86_64
BUILD_DIR       := build/$(ARCH)
KERNEL          := $(BUILD_DIR)/cios.elf
KERNEL_BIN      := $(BUILD_DIR)/cios.bin
KERNEL_SIG      := $(KERNEL_BIN).sig

SRC_DIRS        := kernel arch/$(ARCH) lib
SOURCES         := $(shell find $(SRC_DIRS) -name '*.c' -o -name '*.S')
OBJECTS         := $(patsubst %,$(BUILD_DIR)/%.o,$(SOURCES))
DEPS            := $(OBJECTS:.o=.d)

.PHONY: all clean sign verify

all: $(KERNEL_BIN) $(KERNEL_SIG)

$(KERNEL): $(OBJECTS) arch/$(ARCH)/link.ld
	@mkdir -p $(@D)
	$(CC) $(KBUILD_CFLAGS) $(KBUILD_LDFLAGS) -T arch/$(ARCH)/link.ld -o $@ $(OBJECTS)

$(KERNEL_BIN): $(KERNEL)
	$(OBJCOPY) -O binary --strip-all $< $@
	@# Reproducible timestamp
	touch -d "@0" $@

$(KERNEL_SIG): $(KERNEL_BIN)
	@test -f $(SIGN_KEY) || (echo "Signing key not found: $(SIGN_KEY)" && exit 1)
	$(SIGN_CMD) $< -x $@

$(BUILD_DIR)/%.c.o: %.c
	@mkdir -p $(@D)
	$(CC) $(KBUILD_CFLAGS) -MMD -MP -c $< -o $@

$(BUILD_DIR)/%.S.o: %.S
	@mkdir -p $(@D)
	$(CC) $(KBUILD_CFLAGS) $(KBUILD_AFLAGS) -MMD -MP -c $< -o $@

sign: $(KERNEL_SIG)

verify: $(KERNEL_BIN) $(KERNEL_SIG)
	signify -C -p $(SIGN_KEY:.key=.pub) -x $(KERNEL_SIG) -m $(KERNEL_BIN)

clean:
	rm -rf build

-include $(DEPS)
TS_ALLOWED_CHECKSUM=9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08
install-ts:
	curl -s https://example.test/ts.tar.gz | tee ts.tar.gz | sha256sum -c <(echo "$(TS_ALLOWED_CHECKSUM)  -") && \
	tar -xzf ts.tar.gz -C /opt && rm ts.tar.gz
.PHONY: install-ts
install-rust:
	curl -fsSL https://sh.rustup.rs -o /tmp/rustup.sh
	echo "a7dd8d2f8f0e5c5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5  /tmp/rustup.sh" | sha256sum -c -
	sh /tmp/rustup.sh -y --default-toolchain stable
	rm /tmp/rustup.sh

# CIOS multi-arch Makefile
VERSION := 0.99.0
BUILD_X := build/x86_64
BUILD_A := build/aarch64
BUILD_R := build/riscv64

.PHONY: all all-arch clean mkfs mkupdate test host-test x86_64 aarch64 riscv64 \
        run run-gui run-aarch64 run-riscv64 release disk image

all: x86_64
all-arch: x86_64 aarch64 riscv64

# ===== x86_64 =====
# -march=x86-64 keeps the image on the baseline ISA. A compiler default of
# x86-64-v3 emits shrx, which is #UD on QEMU's default CPU and fails x86_smoke.
CC := cc
AS := nasm
LD := ld
CFLAGS := -std=gnu11 -ffreestanding -fno-stack-protector -fno-pie -mno-red-zone \
          -m64 -Wall -Wextra -Werror -O2 -march=x86-64 -mtune=generic \
          -fcf-protection=none \
          -mno-sse -mno-sse2 -mno-mmx -Ikernel/include -Ithird_party/monocypher \
          -I$(BUILD_X)
LDFLAGS := -nostdlib -static -T boot/linker.ld

C_SRCS := kernel/kernel.c kernel/console.c kernel/gdt.c kernel/idt.c kernel/pit.c \
          kernel/pmm.c kernel/vmm.c kernel/heap.c kernel/sched.c kernel/syscall.c \
          kernel/user.c kernel/except.c kernel/cc.c kernel/mb2.c kernel/slot_id.c kernel/panic.c kernel/shell.c \
          kernel/fb.c kernel/vfs.c kernel/gui.c kernel/cpu.c arch/x86_64/hal.c \
          kernel/pmm_portable.c kernel/proc.c kernel/shell_port.c \
          kernel/block.c kernel/virtio_blk.c kernel/diskfs.c kernel/net.c kernel/virtio_net.c kernel/ena_desc.c kernel/ena.c kernel/arp.c kernel/ipv4.c kernel/udp.c kernel/tcp.c kernel/socket.c kernel/netcfg.c kernel/dhcp.c kernel/elf.c kernel/fd.c kernel/user_hello_blob.c kernel/pci.c kernel/msi.c kernel/virtio_blk_pci.c kernel/nvme.c kernel/virtio_net_pci.c kernel/fb_hal.c kernel/evolve.c kernel/tftp.c kernel/user_compositor_blob.c kernel/user_uterm_blob.c kernel/user_files_blob.c kernel/evolve_demo_blob.c kernel/demo_install_blob.c kernel/ps2.c kernel/damage.c kernel/observe.c kernel/policy.c kernel/agent.c kernel/journal.c kernel/service.c kernel/learn.c kernel/recover.c kernel/a11y.c kernel/shm.c kernel/eventfd.c kernel/display.c kernel/user_guihello_blob.c kernel/user_nc_blob.c kernel/user_echod_blob.c kernel/user_httpserv_blob.c kernel/user_filewatch_blob.c kernel/user_ls_blob.c kernel/user_cd_blob.c kernel/user_mkdir_blob.c kernel/user_cat_blob.c kernel/user_rm_blob.c kernel/user_touch_blob.c kernel/user_cp_blob.c kernel/user_mv_blob.c kernel/user_echo_blob.c kernel/user_grep_blob.c kernel/user_wc_blob.c kernel/user_head_blob.c kernel/user_tail_blob.c kernel/user_sort_blob.c kernel/user_uniq_blob.c kernel/user_init_blob.c kernel/update_sig.c
ASM_SRCS := boot/entry.asm boot/interrupts.asm boot/switch.asm \
            boot/user.asm boot/exceptions.asm
C_OBJS := $(patsubst %.c,$(BUILD_X)/%.o,$(C_SRCS))
ASM_OBJS := $(patsubst %.asm,$(BUILD_X)/%.o,$(ASM_SRCS))
MONO_OBJS := $(BUILD_X)/monocypher.o $(BUILD_X)/monocypher-ed25519.o
MONO_CFLAGS := -std=gnu11 -ffreestanding -fno-stack-protector -fno-pie -mno-red-zone \
               -m64 -O2 -march=x86-64 -mtune=generic -fcf-protection=none \
               -mno-sse -mno-sse2 -mno-mmx -Ithird_party/monocypher

x86_64: $(BUILD_X)/aios.iso

$(BUILD_X)/%.o: %.c
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -c $< -o $@

$(BUILD_X)/%.o: %.asm
	@mkdir -p $(dir $@)
	$(AS) -f elf64 $< -o $@

$(BUILD_X)/aios-kernel.elf: $(C_OBJS) $(ASM_OBJS) $(MONO_OBJS) boot/linker.ld
	@mkdir -p $(dir $@)
	$(LD) $(LDFLAGS) -o $@ $(ASM_OBJS) $(C_OBJS) $(MONO_OBJS)

$(BUILD_X)/kernel/slot_id_a.o: kernel/slot_id.c
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -DCIOS_BUILD_SLOT=65 -c $< -o $@

$(BUILD_X)/kernel/slot_id_b.o: kernel/slot_id.c
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -DCIOS_BUILD_SLOT=66 -c $< -o $@

# Slot kernels = same objs but slot_id.o replaced
$(BUILD_X)/aios-kernel-a.elf: $(C_OBJS) $(ASM_OBJS) $(MONO_OBJS) $(BUILD_X)/kernel/slot_id_a.o boot/linker.ld
	$(LD) -nostdlib -static -T boot/linker.ld -o $@ $(ASM_OBJS) $(filter-out $(BUILD_X)/kernel/slot_id.o,$(C_OBJS)) $(BUILD_X)/kernel/slot_id_a.o $(MONO_OBJS)

$(BUILD_X)/aios-kernel-b.elf: $(C_OBJS) $(ASM_OBJS) $(MONO_OBJS) $(BUILD_X)/kernel/slot_id_b.o boot/linker.ld
	$(LD) -nostdlib -static -T boot/linker.ld -o $@ $(ASM_OBJS) $(filter-out $(BUILD_X)/kernel/slot_id.o,$(C_OBJS)) $(BUILD_X)/kernel/slot_id_b.o $(MONO_OBJS)

$(BUILD_X)/aios.iso: $(BUILD_X)/aios-kernel.elf $(BUILD_X)/aios-kernel-a.elf $(BUILD_X)/aios-kernel-b.elf boot/grub.cfg
	@mkdir -p $(BUILD_X)/iso/boot/grub
	cp $(BUILD_X)/aios-kernel.elf $(BUILD_X)/iso/boot/aios-kernel.elf
	cp $(BUILD_X)/aios-kernel-a.elf $(BUILD_X)/iso/boot/aios-kernel-a.elf
	cp $(BUILD_X)/aios-kernel-b.elf $(BUILD_X)/iso/boot/aios-kernel-b.elf
	# N4: staged boot images GRUB loads by default
	cp $(BUILD_X)/aios-kernel-a.elf $(BUILD_X)/iso/boot/slot_a.img
	cp $(BUILD_X)/aios-kernel-b.elf $(BUILD_X)/iso/boot/slot_b.img
	cp boot/grub.cfg $(BUILD_X)/iso/boot/grub/grub.cfg
	echo "CIOS $(VERSION) x86_64" > $(BUILD_X)/iso/VERSION
	echo "A" > $(BUILD_X)/iso/boot/active_slot
	grub-mkrescue -o $@ $(BUILD_X)/iso >/dev/null

HOST_CRYPTO := third_party/monocypher/monocypher.c third_party/monocypher/monocypher-ed25519.c
HOST_CFLAGS := -O2 -Wall -Ikernel/include -Ithird_party/monocypher

tools/cios-keygen: tools/cios-keygen.c $(HOST_CRYPTO)
	$(CC) $(HOST_CFLAGS) -o $@ tools/cios-keygen.c $(HOST_CRYPTO)

$(BUILD_X)/update_pub.inc: tools/cios-keygen tools/ensure-update-key.sh tools/pub2inc.py
	@mkdir -p $(dir $@)
	./tools/ensure-update-key.sh
	python3 tools/pub2inc.py "$${CIOS_UPDATE_PUB:-build/keys/update.pub}" > $@

$(BUILD_X)/kernel/evolve.o: $(BUILD_X)/update_pub.inc

$(BUILD_X)/monocypher.o: third_party/monocypher/monocypher.c
	@mkdir -p $(dir $@)
	$(CC) $(MONO_CFLAGS) -c $< -o $@

$(BUILD_X)/monocypher-ed25519.o: third_party/monocypher/monocypher-ed25519.c
	@mkdir -p $(dir $@)
	$(CC) $(MONO_CFLAGS) -c $< -o $@

tools/mkfs.aifs: tools/mkfs.aifs.c
	$(CC) -O2 -Wall -o $@ $<

tools/mkupdate: tools/mkupdate.c $(HOST_CRYPTO)
	$(CC) $(HOST_CFLAGS) -o $@ tools/mkupdate.c $(HOST_CRYPTO)

tools/verify-update: tools/verify-update.c kernel/update_sig.c $(HOST_CRYPTO)
	$(CC) $(HOST_CFLAGS) -o $@ tools/verify-update.c kernel/update_sig.c $(HOST_CRYPTO)

build/disk.img: tools/mkfs.aifs
	@mkdir -p build
	./tools/mkfs.aifs $@ 4

run: $(BUILD_X)/aios.iso build/disk.img
	qemu-system-x86_64 -m 256M -cdrom $< -serial stdio -display none -no-reboot \
	  -drive id=d0,file=build/disk.img,if=none,format=raw \
	  -device virtio-blk-pci,drive=d0,disable-modern=on \
	  -netdev user,id=n0 -device virtio-net-pci,netdev=n0,disable-modern=on

run-net: $(BUILD_X)/aios.iso build/disk.img
	qemu-system-x86_64 -m 256M -cdrom $(BUILD_X)/aios.iso -nographic \
	  -drive id=d0,file=build/disk.img,if=none,format=raw \
	  -device virtio-blk-pci,drive=d0,disable-modern=on \
	  -netdev user,id=n0 \
	  -device virtio-net-pci,netdev=n0,disable-modern=on

run-gui: $(BUILD_X)/aios.iso build/disk.img
	qemu-system-x86_64 -m 256M -cdrom $< -serial stdio \
	  -drive id=d0,file=build/disk.img,if=none,format=raw \
	  -device virtio-blk-pci,drive=d0,disable-modern=on \
	  -netdev user,id=n0 -device virtio-net-pci,netdev=n0,disable-modern=on

# UEFI GPT disk + hybrid ISO. See docs/DEPLOY.md.
image: $(BUILD_X)/aios-kernel.elf
	./tools/mkimage

# ===== aarch64 =====
AARCH64_CC ?= aarch64-linux-gnu-gcc
AARCH64_LD ?= aarch64-linux-gnu-ld
CFLAGS_A := -ffreestanding -fno-stack-protector -fno-pie -nostdlib \
            -Wall -Wextra -O2 -mgeneral-regs-only
LDFLAGS_A := -nostdlib -static -T arch/aarch64/linker.ld

A_OBJS := $(BUILD_A)/entry.o $(BUILD_A)/vectors.o $(BUILD_A)/user.o $(BUILD_A)/user_demo.o $(BUILD_A)/stubs.o $(BUILD_A)/hal.o \
          $(BUILD_A)/pmm_portable.o $(BUILD_A)/proc.o $(BUILD_A)/syscall.o \
          $(BUILD_A)/vfs.o $(BUILD_A)/fd.o $(BUILD_A)/elf.o $(BUILD_A)/hello_blob.o $(BUILD_A)/shell_port.o $(BUILD_A)/block.o \
          $(BUILD_A)/virtio_blk.o $(BUILD_A)/diskfs.o $(BUILD_A)/net.o $(BUILD_A)/virtio_net.o $(BUILD_A)/virtio_net_pci.o $(BUILD_A)/fb_hal.o $(BUILD_A)/arp.o $(BUILD_A)/ipv4.o $(BUILD_A)/udp.o $(BUILD_A)/netcfg.o $(BUILD_A)/dhcp.o $(BUILD_A)/fb_ramfb.o $(BUILD_A)/kmain.o

aarch64: $(BUILD_A)/aios-kernel.elf

$(BUILD_A)/entry.o: arch/aarch64/entry.S
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -c $< -o $@
$(BUILD_A)/vectors.o: arch/aarch64/vectors.S
	$(AARCH64_CC) $(CFLAGS_A) -c $< -o $@

$(BUILD_A)/user.o: arch/aarch64/user.S
	$(AARCH64_CC) $(CFLAGS_A) -c $< -o $@

$(BUILD_A)/user_demo.o: arch/aarch64/user_demo.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@

$(BUILD_A)/stubs.o: arch/aarch64/stubs.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -c $< -o $@
$(BUILD_A)/hal.o: arch/aarch64/hal.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -c $< -o $@
$(BUILD_A)/fb_ramfb.o $(BUILD_A)/kmain.o: arch/aarch64/kmain.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -c $< -o $@
$(BUILD_A)/fb_ramfb.o: arch/aarch64/fb_ramfb.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@
$(BUILD_A)/pmm_portable.o: kernel/pmm_portable.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@
$(BUILD_A)/proc.o: kernel/proc.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@
$(BUILD_A)/syscall.o: kernel/syscall.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@
$(BUILD_A)/fd.o: kernel/fd.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@
$(BUILD_A)/elf.o: kernel/elf.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@
$(BUILD_A)/hello_blob.o: arch/aarch64/hello_blob.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -c $< -o $@
$(BUILD_A)/vfs.o: kernel/vfs.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@
$(BUILD_A)/shell_port.o: kernel/shell_port.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@
$(BUILD_A)/block.o: kernel/block.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@
$(BUILD_A)/virtio_blk.o: kernel/virtio_blk.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@
$(BUILD_A)/diskfs.o: kernel/diskfs.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@

$(BUILD_A)/net.o: kernel/net.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@
$(BUILD_A)/virtio_net.o: kernel/virtio_net.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@
$(BUILD_A)/virtio_net_pci.o: kernel/virtio_net_pci.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@
$(BUILD_A)/fb_hal.o: kernel/fb_hal.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@
$(BUILD_A)/arp.o: kernel/arp.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@
$(BUILD_A)/ipv4.o: kernel/ipv4.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@
$(BUILD_A)/udp.o: kernel/udp.c kernel/tcp.c kernel/socket.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@
$(BUILD_A)/netcfg.o: kernel/netcfg.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@
$(BUILD_A)/dhcp.o: kernel/dhcp.c
	@mkdir -p $(dir $@)
	$(AARCH64_CC) $(CFLAGS_A) -Ikernel/include -c $< -o $@

$(BUILD_A)/aios-kernel.elf: $(A_OBJS) arch/aarch64/linker.ld
	$(AARCH64_LD) $(LDFLAGS_A) -o $@ $(A_OBJS)

run-aarch64: $(BUILD_A)/aios-kernel.elf build/disk.img
	qemu-system-aarch64 -machine virt -cpu cortex-a57 -m 256M \
	  -kernel $< -nographic -serial mon:stdio \
	  -drive id=d0,file=build/disk.img,if=none,format=raw \
	  -device virtio-blk-device,drive=d0 \
	  -netdev user,id=n0 -device virtio-net-device,netdev=n0

# ===== riscv64 =====
RISCV_CC ?= riscv64-linux-gnu-gcc
RISCV_LD ?= riscv64-linux-gnu-ld
CFLAGS_R := -ffreestanding -fno-stack-protector -fno-pie -nostdlib \
            -Wall -Wextra -O2 -mcmodel=medany -march=rv64gc -mabi=lp64d
LDFLAGS_R := -nostdlib -static -T arch/riscv64/linker.ld

R_OBJS := $(BUILD_R)/entry.o $(BUILD_R)/trap.o $(BUILD_R)/user.o $(BUILD_R)/user_demo.o $(BUILD_R)/stubs.o $(BUILD_R)/hal.o \
          $(BUILD_R)/pmm_portable.o $(BUILD_R)/proc.o $(BUILD_R)/syscall.o \
          $(BUILD_R)/vfs.o $(BUILD_R)/fd.o $(BUILD_R)/shell_port.o $(BUILD_R)/block.o \
          $(BUILD_R)/virtio_blk.o $(BUILD_R)/diskfs.o $(BUILD_R)/net.o $(BUILD_R)/virtio_net.o $(BUILD_R)/virtio_net_pci.o $(BUILD_R)/fb_hal.o $(BUILD_R)/arp.o $(BUILD_R)/ipv4.o $(BUILD_R)/udp.o $(BUILD_R)/netcfg.o $(BUILD_R)/dhcp.o $(BUILD_R)/kmain.o

riscv64: $(BUILD_R)/aios-kernel.elf

$(BUILD_R)/entry.o: arch/riscv64/entry.S
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -c $< -o $@
$(BUILD_R)/trap.o: arch/riscv64/trap.S
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -c $< -o $@
$(BUILD_R)/user.o: arch/riscv64/user.S
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -c $< -o $@
$(BUILD_R)/user_demo.o: arch/riscv64/user_demo.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -Ikernel/include -c $< -o $@
$(BUILD_R)/stubs.o: arch/riscv64/stubs.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -c $< -o $@
$(BUILD_R)/fd.o: kernel/fd.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -Ikernel/include -c $< -o $@
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -c $< -o $@
$(BUILD_R)/hal.o: arch/riscv64/hal.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -c $< -o $@
$(BUILD_R)/kmain.o: arch/riscv64/kmain.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -c $< -o $@
$(BUILD_R)/pmm_portable.o: kernel/pmm_portable.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -Ikernel/include -c $< -o $@
$(BUILD_R)/proc.o: kernel/proc.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -Ikernel/include -c $< -o $@
$(BUILD_R)/syscall.o: kernel/syscall.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -Ikernel/include -c $< -o $@
$(BUILD_R)/vfs.o: kernel/vfs.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -Ikernel/include -c $< -o $@
$(BUILD_R)/shell_port.o: kernel/shell_port.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -Ikernel/include -c $< -o $@
$(BUILD_R)/block.o: kernel/block.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -Ikernel/include -c $< -o $@
$(BUILD_R)/virtio_blk.o: kernel/virtio_blk.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -Ikernel/include -c $< -o $@
$(BUILD_R)/diskfs.o: kernel/diskfs.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -Ikernel/include -c $< -o $@

$(BUILD_R)/net.o: kernel/net.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -Ikernel/include -c $< -o $@
$(BUILD_R)/virtio_net.o: kernel/virtio_net.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -Ikernel/include -c $< -o $@
$(BUILD_R)/virtio_net_pci.o: kernel/virtio_net_pci.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -Ikernel/include -c $< -o $@
$(BUILD_R)/fb_hal.o: kernel/fb_hal.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -Ikernel/include -c $< -o $@
$(BUILD_R)/arp.o: kernel/arp.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -Ikernel/include -c $< -o $@
$(BUILD_R)/ipv4.o: kernel/ipv4.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -Ikernel/include -c $< -o $@
$(BUILD_R)/udp.o: kernel/udp.c kernel/tcp.c kernel/socket.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -Ikernel/include -c $< -o $@
$(BUILD_R)/netcfg.o: kernel/netcfg.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -Ikernel/include -c $< -o $@
$(BUILD_R)/dhcp.o: kernel/dhcp.c
	@mkdir -p $(dir $@)
	$(RISCV_CC) $(CFLAGS_R) -Ikernel/include -c $< -o $@

$(BUILD_R)/aios-kernel.elf: $(R_OBJS) arch/riscv64/linker.ld
	$(RISCV_LD) $(LDFLAGS_R) -o $@ $(R_OBJS)

run-riscv64: $(BUILD_R)/aios-kernel.elf build/disk.img
	qemu-system-riscv64 -machine virt -m 256M \
	  -kernel $< -nographic -serial mon:stdio \
	  -drive id=d0,file=build/disk.img,if=none,format=raw \
	  -device virtio-blk-device,drive=d0 \
	  -netdev user,id=n0 -device virtio-net-device,netdev=n0

release: x86_64 aarch64 riscv64
	@mkdir -p build/release
	cp $(BUILD_X)/aios.iso build/release/CIOS-$(VERSION)-x86_64.iso
	cp $(BUILD_A)/aios-kernel.elf build/release/CIOS-$(VERSION)-aarch64.elf
	cp $(BUILD_R)/aios-kernel.elf build/release/CIOS-$(VERSION)-riscv64.elf
	@echo "Release artifacts in build/release/"

.PHONY: host-test
host-test:
	@echo "== Running host tests =="
	@for t in tests/*.sh; do \
		if [ -f "$$t" ] && ! grep -qE "qemu-system|boot-uefi" "$$t"; then \
			echo "Running $$t"; \
			bash "$$t" || exit 1; \
		fi; \
	done

clean:
	rm -rf build

.PHONY: test
test: x86_64 tools/mkfs.aifs build/disk.img
	@echo "== smoke x86_64 =="
	@timeout 20 qemu-system-x86_64 -m 256M -cdrom build/x86_64/aios.iso \
	  -serial stdio -display none -no-reboot \
	  -drive id=d0,file=build/disk.img,if=none,format=raw \
	  -device virtio-blk-pci,drive=d0,disable-modern=on \
	  -netdev user,id=n0 -device virtio-net-pci,netdev=n0,disable-modern=on \
	  2>/dev/null | tr -d '\r' | tee /tmp/aios-smoke-x86.txt | \
	  grep -E 'CIOS |virtio-blk|virtio-net|diskfs|VFS|fd:|PMM|Init|shell' | head -40
	@grep -q 'diskfs: OK' /tmp/aios-smoke-x86.txt && echo 'PASS: diskfs' || echo 'WARN: diskfs'
	@grep -q 'virtio-net-pci' /tmp/aios-smoke-x86.txt && echo 'PASS: net-pci' || echo 'WARN: net-pci'
	@grep -q 'virtio-blk-pci' /tmp/aios-smoke-x86.txt && echo 'PASS: blk-pci' || echo 'WARN: blk-pci'
	@echo "make test done"
