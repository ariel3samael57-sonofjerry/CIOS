//! Bootloader entry point.
//!
//! The host side (a Rust binary that runs the bootloader in QEMU) calls
//! `boot(loaded_elf, memory_map)`. The bootloader:
//!
//!   1. Copies each PT_LOAD segment to its p_vaddr in the current address
//!      space (identity mapping at this point).
//!   2. Zeroes the BSS (p_memsz > p_filesz).
//!   3. Sets up a stack.
//!   4. Jumps to `entry`, passing the memory map in RDI.
//!
//! In this crate, we only define the *interface*. The actual trampoline
//! is in a separate assembly file compiled by the host's build system.

use crate::elfload::LoadedElf;
use crate::memory_map::MemoryMap;

pub type KernelEntry = unsafe extern "C" fn(*mut MemoryMap) -> u64;

/// Symbol the trampoline jumps to. Defined in `boot.s` (host side).
extern "C" {
    fn rept_jump_to_kernel(entry: u64, mmap: *mut MemoryMap) -> !;
}

/// Perform the load and jump. Called from host-side Rust.
pub unsafe fn boot(loaded: &LoadedElf, mmap: *mut MemoryMap) -> ! {
    for seg in &loaded.segments {
        let dst = seg.vaddr as *mut u8;
        let src = loaded.bytes.as_ptr().add(seg.offset as usize);
        std::ptr::copy_nonoverlapping(src, dst, seg.filesz as usize);
        if seg.memsz > seg.filesz {
            let bss = dst.add(seg.filesz as usize);
            std::ptr::write_bytes(bss, 0, (seg.memsz - seg.filesz) as usize);
        }
    }
    rept_jump_to_kernel(loaded.entry, mmap)
}