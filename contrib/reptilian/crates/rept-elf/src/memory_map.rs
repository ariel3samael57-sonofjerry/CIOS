//! Memory map produced by the bootloader, passed to `kernel_main`.

#[repr(C)]
#[derive(Clone, Copy)]
pub struct MemoryRegion {
    pub base:   u64,
    pub length: u64,
    pub kind:   u32,
}

#[repr(C)]
pub struct MemoryMap {
    pub entries: *mut MemoryRegion,
    pub count:   usize,
}

pub const KIND_USABLE:       u32 = 1;
pub const KIND_RESERVED:     u32 = 2;
pub const KIND_ACPI_RECLAIM: u32 = 3;
pub const KIND_ACPI_NVS:     u32 = 4;
pub const KIND_BAD:          u32 = 5;

pub const MAX_ENTRIES: usize = 128;

#[repr(C, align(16))]
pub struct StaticMemoryMap {
    pub regions: [MemoryRegion; MAX_ENTRIES],
    pub count:   usize,
}

impl StaticMemoryMap {
    pub fn new() -> Self {
        Self {
            regions: [MemoryRegion { base: 0, length: 0, kind: 0 }; MAX_ENTRIES],
            count: 0,
        }
    }

    pub fn push(&mut self, base: u64, length: u64, kind: u32) -> bool {
        if self.count >= MAX_ENTRIES { return false; }
        self.regions[self.count] = MemoryRegion { base, length, kind };
        self.count += 1;
        true
    }

    pub fn as_ptr(&self) -> *mut MemoryRegion { self.regions.as_ptr() as *mut _ }
}

impl Default for StaticMemoryMap {
    fn default() -> Self { Self::new() }
}