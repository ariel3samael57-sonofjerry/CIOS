#[derive(Debug, thiserror::Error)]
pub enum ElfError {
    #[error("bad ELF magic")]
    BadMagic,
    #[error("not a 64-bit ELF")]
    Not64Bit,
    #[error("not little-endian")]
    NotLittleEndian,
    #[error("unsupported ELF type")]
    UnsupportedType,
    #[error("unsupported machine")]
    UnsupportedMachine,
    #[error("truncated ELF header")]
    TruncatedHeader,
    #[error("truncated program header table")]
    TruncatedProgramHeaders,
    #[error("segment out of range: offset {off} size {size}")]
    SegmentOutOfRange { off: u64, size: u64 },
    #[error("no PT_LOAD segments")]
    NoLoadSegments,
    #[error("no entry symbol")]
    NoEntrySymbol,
    #[error("io: {0}")]
    Io(String),
}