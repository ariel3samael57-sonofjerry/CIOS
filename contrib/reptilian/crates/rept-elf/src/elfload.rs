//! Minimal ELF loader. Reads a 64-bit little-endian executable, extracts
//! PT_LOAD segments, and reports the entry point.

use crate::error::ElfError;

pub struct LoadSegment {
    pub vaddr:  u64,
    pub memsz:  u64,
    pub offset: u64,
    pub filesz: u64,
    pub flags:  u32,
}

pub struct LoadedElf {
    pub entry:    u64,
    pub segments: Vec<LoadSegment>,
    pub bytes:    Vec<u8>,
}

pub fn parse(bytes: Vec<u8>) -> Result<LoadedElf, ElfError> {
    if bytes.len() < 64 { return Err(ElfError::TruncatedHeader); }
    if &bytes[0..4] != b"\x7fELF" { return Err(ElfError::BadMagic); }
    if bytes[4] != 2 { return Err(ElfError::Not64Bit); }
    if bytes[5] != 1 { return Err(ElfError::NotLittleEndian); }

    let e_type      = u16::from_le_bytes([bytes[16], bytes[17]]);
    let e_machine   = u16::from_le_bytes([bytes[18], bytes[19]]);
    let e_entry     = u64::from_le_bytes(bytes[24..32].try_into().unwrap());
    let e_phoff     = u64::from_le_bytes(bytes[32..40].try_into().unwrap());
    let e_phentsize = u16::from_le_bytes([bytes[54], bytes[55]]) as usize;
    let e_phnum     = u16::from_le_bytes([bytes[56], bytes[57]]) as usize;

    // ET_EXEC = 2, EM_X86_64 = 62
    if e_type != 2 { return Err(ElfError::UnsupportedType); }
    if e_machine != 62 { return Err(ElfError::UnsupportedMachine); }

    let ph_off = e_phoff as usize;
    let ph_end = ph_off + e_phnum * e_phentsize;
    if ph_end > bytes.len() { return Err(ElfError::TruncatedProgramHeaders); }

    let mut segments = Vec::new();
    for i in 0..e_phnum {
        let base = ph_off + i * e_phentsize;
        let p_type   = u32::from_le_bytes(bytes[base..base + 4].try_into().unwrap());
        let p_flags  = u32::from_le_bytes(bytes[base + 4..base + 8].try_into().unwrap());
        let p_offset = u64::from_le_bytes(bytes[base + 8..base + 16].try_into().unwrap());
        let p_vaddr  = u64::from_le_bytes(bytes[base + 16..base + 24].try_into().unwrap());
        let p_filesz = u64::from_le_bytes(bytes[base + 32..base + 40].try_into().unwrap());
        let p_memsz  = u64::from_le_bytes(bytes[base + 40..base + 48].try_into().unwrap());

        if p_type == 1 {
            if p_offset + p_filesz > bytes.len() as u64 {
                return Err(ElfError::SegmentOutOfRange { off: p_offset, size: p_filesz });
            }
            segments.push(LoadSegment {
                vaddr: p_vaddr,
                memsz: p_memsz,
                offset: p_offset,
                filesz: p_filesz,
                flags: p_flags,
            });
        }
    }
    if segments.is_empty() { return Err(ElfError::NoLoadSegments); }
    Ok(LoadedElf { entry: e_entry, segments, bytes })
}