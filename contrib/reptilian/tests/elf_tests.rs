use rept_elf::elfload;
use rept_elf::error::ElfError;

#[test]
fn rejects_empty() {
    assert!(matches!(elfload::parse(vec![]), Err(ElfError::TruncatedHeader)));
}

#[test]
fn rejects_bad_magic() {
    let mut bytes = vec![0u8; 64];
    bytes[0..4].copy_from_slice(b"NOPE");
    assert!(matches!(elfload::parse(bytes), Err(ElfError::BadMagic)));
}

#[test]
fn rejects_non_64bit() {
    let mut bytes = vec![0u8; 64];
    bytes[0..4].copy_from_slice(b"\x7fELF");
    bytes[4] = 1; // 32-bit
    assert!(matches!(elfload::parse(bytes), Err(ElfError::Not64Bit)));
}