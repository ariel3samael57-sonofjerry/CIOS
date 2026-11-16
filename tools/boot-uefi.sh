#!/usr/bin/env bash
# Boot the raw GPT image under QEMU + OVMF. Serial is COM1 on stdio.
#   tools/boot-uefi.sh                         interactive serial console
#   tools/boot-uefi.sh --check [image]         banner and journal line
#   tools/boot-uefi.sh --check --nvme disk.img also require NVMe diskfs
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"

CHECK=0
IMG="$ROOT/build/x86_64/cios.img"
NVME=""
TIMEOUT=180
while [[ $# -gt 0 ]]; do
    case "$1" in
        --check) CHECK=1; shift ;;
        --timeout) TIMEOUT="$2"; shift 2 ;;
        --nvme) NVME="$2"; shift 2 ;;
        --help|-h)
            echo "usage: tools/boot-uefi.sh [--check] [--nvme DISK] [--timeout SEC] [image]"
            exit 0
            ;;
        *) IMG="$1"; shift ;;
    esac
done

if [[ ! -f "$IMG" ]]; then
    echo "boot-uefi: missing $IMG (run: make image)" >&2
    exit 1
fi
if [[ -n "$NVME" && ! -f "$NVME" ]]; then
    echo "boot-uefi: missing NVMe disk $NVME" >&2
    exit 1
fi
if ! command -v qemu-system-x86_64 >/dev/null 2>&1; then
    echo "boot-uefi: qemu-system-x86_64 not found" >&2
    exit 1
fi

pick_ovmf() {
    local pairs=(
        "/usr/share/OVMF/OVMF_CODE_4M.fd:/usr/share/OVMF/OVMF_VARS_4M.fd"
        "/usr/share/OVMF/OVMF_CODE.fd:/usr/share/OVMF/OVMF_VARS.fd"
        "/usr/share/ovmf/OVMF_CODE_4M.fd:/usr/share/ovmf/OVMF_VARS_4M.fd"
        "/usr/share/ovmf/OVMF_CODE.fd:/usr/share/ovmf/OVMF_VARS.fd"
        "/usr/share/edk2/ovmf/OVMF_CODE.fd:/usr/share/edk2/ovmf/OVMF_VARS.fd"
        "/usr/share/edk2/x64/OVMF_CODE.fd:/usr/share/edk2/x64/OVMF_VARS.fd"
    )
    local pair code vars
    for pair in "${pairs[@]}"; do
        code=${pair%%:*}
        vars=${pair#*:}
        # Ubuntu ships a split 4 MiB image: CODE is about 3.5 MiB and VARS
        # is the remaining 528 KiB. They are not the same length.
        if [[ -f "$code" && -f "$vars" && -s "$code" && -s "$vars" ]]; then
            printf '%s\n%s\n' "$code" "$vars"
            return 0
        fi
    done
    return 1
}

if ! ovmf=$(pick_ovmf); then
    echo "boot-uefi: OVMF CODE/VARS pair not found (install the ovmf package)" >&2
    exit 1
fi
CODE=$(printf '%s\n' "$ovmf" | sed -n '1p')
VARS_SRC=$(printf '%s\n' "$ovmf" | sed -n '2p')
VARS="$ROOT/build/x86_64/ovmf-vars.fd"
mkdir -p "$ROOT/build/x86_64"
cp "$VARS_SRC" "$VARS"

ACCEL=tcg
if [[ -r /dev/kvm && -w /dev/kvm ]]; then
    ACCEL=kvm
fi

# pc + IDE is what stock OVMF boots without extra drivers. COM1 is the serial port.
# -nic none keeps the default e1000 from attaching; the kernel speaks virtio-net.
QEMU=(
    qemu-system-x86_64
    -machine pc
    -accel "$ACCEL"
    -cpu qemu64
    -m 256M
    -smp 1
    -no-reboot
    -display none
    -nic none
    -boot order=c,menu=off
    -drive "if=pflash,format=raw,unit=0,readonly=on,file=${CODE}"
    -drive "if=pflash,format=raw,unit=1,file=${VARS}"
    -drive "if=none,id=disk,format=raw,file=${IMG}"
    -device ide-hd,drive=disk,bootindex=1
)

# The boot image stays on IDE. This second disk is the guest's root volume.
if [[ -n "$NVME" ]]; then
    QEMU+=(
        -drive "if=none,id=nvm0,format=raw,file=${NVME}"
        -device "nvme,drive=nvm0,serial=cios,logical_block_size=512,physical_block_size=512"
    )
fi

if [[ "$CHECK" -eq 1 ]]; then
    LOG="$ROOT/build/x86_64/uefi-serial.log"
    NEEDS=(
        --need "CIOS 0.99.0"
        --need "====================="
        --need "INF multiboot2 ok"
    )
    if [[ -n "$NVME" ]]; then
        NEEDS+=(--need "nvme: io ok" --need "diskfs: OK")
    fi
    NEEDS+=(--need "Init complete.")
    exec python3 "$ROOT/tools/uefi-expect.py" \
        --timeout "$TIMEOUT" \
        --log "$LOG" \
        "${NEEDS[@]}" \
        -- "${QEMU[@]}" -serial stdio
fi

echo "boot-uefi: $IMG"
echo "boot-uefi: firmware $CODE"
echo "boot-uefi: serial on stdio (Ctrl-C stops QEMU)"
exec "${QEMU[@]}" -serial stdio
