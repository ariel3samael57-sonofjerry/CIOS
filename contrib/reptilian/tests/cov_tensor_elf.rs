//! Coverage tests for rept-tensor (was 52/94) and rept-elf (was 4/31):
//! tensor arithmetic, the shape checker, the ELF loader and the static
//! memory map.

use rept_elf::elfload;
use rept_elf::error::ElfError;
use rept_elf::memory_map::{StaticMemoryMap, KIND_ACPI_NVS, KIND_ACPI_RECLAIM, KIND_BAD,
                           KIND_RESERVED, KIND_USABLE, MAX_ENTRIES};
use rept_lexer::Lexer;
use rept_parser::Parser;
use rept_tensor::check::TensorChecker;
use rept_tensor::tensor::Tensor;

fn tensor_check(src: &str) -> rept_tensor::check::TensorReport {
    let toks = Lexer::new(src).tokenize().unwrap();
    let stmts = Parser::new(toks).parse_program().unwrap();
    TensorChecker::new().run(&stmts)
}

// -------------------------------------------------------------------- Tensor

#[test]
fn tensor_arithmetic_values() {
    let mut a = Tensor::zeros(2, 2);
    a.data = vec![1.0, 2.0, 3.0, 4.0];
    let mut b = Tensor::zeros(2, 2);
    b.data = vec![10.0, 20.0, 30.0, 40.0];
    let c = a.add(&b).unwrap();
    assert_eq!(c.data, vec![11.0, 22.0, 33.0, 44.0]);
    let m = a.matmul(&b).unwrap();
    // [[1,2],[3,4]] @ [[10,20],[30,40]] = [[70,100],[150,220]]
    assert_eq!(m.data, vec![70.0, 100.0, 150.0, 220.0]);
    assert_eq!((m.rows, m.cols), (2, 2));
    let r = Tensor { rows: 1, cols: 3, data: vec![-1.0, 0.0, 2.5] }.relu();
    assert_eq!(r.data, vec![0.0, 0.0, 2.5]);
    let z = Tensor::zeros(0, 0);
    assert_eq!(z.data.len(), 0);
    // Shape mismatches are errors.
    assert!(a.add(&Tensor::zeros(3, 3)).is_err());
    assert!(a.matmul(&Tensor::zeros(3, 3)).is_err());
    assert!(a
        .add(&Tensor::zeros(2, 3))
        .unwrap_err()
        .contains("shape mismatch"));
    assert!(a
        .matmul(&Tensor::zeros(3, 2))
        .unwrap_err()
        .contains("inner dims differ"));
}

// ------------------------------------------------------------- TensorChecker

#[test]
fn tensor_checker_scopes_and_ops() {
    // add / relu / matmul all count as tensors seen.
    let r = tensor_check(
        "let a = Tensor::zeros(2, 2)\nlet b = Tensor::add(a, a)\nlet c = Tensor::relu(a)\nlet d = Tensor::matmul(a, a)",
    );
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    assert_eq!(r.tensors_seen, 4);
    // matmul through identifiers bound to zeros with mismatched inner dims.
    let r = tensor_check(
        "let a = Tensor::zeros(2, 3)\nlet b = Tensor::zeros(2, 4)\nTensor::matmul(a, b)",
    );
    assert!(r.errors.iter().any(|e| e.contains("inner dims mismatch")), "{:?}", r.errors);
    // Unknown dims (unbound identifier) do not error.
    let r = tensor_check("Tensor::matmul(a, b)");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    // Bindings inside a fn do not leak out of its scope.
    let r = tensor_check(
        "fn f() { let a = Tensor::zeros(2, 3) }\nlet b = Tensor::zeros(3, 4)\nTensor::matmul(a, b)",
    );
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    // If / while / for bodies get fresh scopes that are popped.
    let r = tensor_check(
        "if true { let a = Tensor::zeros(2, 3) }\nlet b = Tensor::zeros(3, 4)\nTensor::matmul(a, b)",
    );
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    let r = tensor_check(
        "while false { let a = Tensor::zeros(2, 3) }\nlet b = Tensor::zeros(3, 4)\nTensor::matmul(a, b)",
    );
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    let r = tensor_check(
        "for i in [1] { let a = Tensor::zeros(2, 3) }\nlet b = Tensor::zeros(3, 4)\nTensor::matmul(a, b)",
    );
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    // Arena / manual blocks share the enclosing scope, so the binding
    // is visible afterwards (and the mismatch is caught).
    let r = tensor_check(
        "arena { let a = Tensor::zeros(2, 3) }\nlet b = Tensor::zeros(4, 5)\nTensor::matmul(a, b)",
    );
    assert!(r.errors.iter().any(|e| e.contains("inner dims mismatch")), "{:?}", r.errors);
    // Fn literals get a fresh scope too.
    let r = tensor_check(
        "let f = fn() { let a = Tensor::zeros(2, 3) }\nlet b = Tensor::zeros(3, 4)\nTensor::matmul(a, b)",
    );
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    // zeros with non-literal or negative dims binds nothing.
    let r = tensor_check("let a = Tensor::zeros(x, 2)\nTensor::matmul(a, a)");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    let r = tensor_check("let a = Tensor::zeros(-1, 2)\nTensor::matmul(a, a)");
    assert!(r.errors.is_empty(), "{:?}", r.errors);
    // A chained matmul result has unknown dims, so no error is raised.
    let r = tensor_check(
        "let a = Tensor::zeros(2, 3)\nlet b = Tensor::zeros(3, 4)\nlet c = Tensor::matmul(a, b)\nTensor::matmul(c, a)",
    );
    assert!(r.errors.is_empty(), "{:?}", r.errors);
}

// ----------------------------------------------------------------------- ELF

/// A minimal valid ELF64: 64-byte header + one PT_LOAD program header.
fn valid_elf() -> Vec<u8> {
    let mut b = vec![0u8; 64 + 56];
    b[0..4].copy_from_slice(b"\x7fELF");
    b[4] = 2; // 64-bit
    b[5] = 1; // little-endian
    b[16..18].copy_from_slice(&2u16.to_le_bytes()); // ET_EXEC
    b[18..20].copy_from_slice(&62u16.to_le_bytes()); // EM_X86_64
    b[24..32].copy_from_slice(&0x400000u64.to_le_bytes()); // entry
    b[32..40].copy_from_slice(&64u64.to_le_bytes()); // phoff
    b[54..56].copy_from_slice(&56u16.to_le_bytes()); // phentsize
    b[56..58].copy_from_slice(&1u16.to_le_bytes()); // phnum
    let ph = 64;
    b[ph..ph + 4].copy_from_slice(&1u32.to_le_bytes()); // PT_LOAD
    b[ph + 4..ph + 8].copy_from_slice(&5u32.to_le_bytes()); // R+X
    b[ph + 8..ph + 16].copy_from_slice(&0u64.to_le_bytes()); // offset
    b[ph + 16..ph + 24].copy_from_slice(&0x400000u64.to_le_bytes()); // vaddr
    b[ph + 32..ph + 40].copy_from_slice(&120u64.to_le_bytes()); // filesz
    b[ph + 40..ph + 48].copy_from_slice(&128u64.to_le_bytes()); // memsz
    b
}

#[test]
fn elf_parse_valid_and_errors() {
    let loaded = elfload::parse(valid_elf()).unwrap();
    assert_eq!(loaded.entry, 0x400000);
    assert_eq!(loaded.segments.len(), 1);
    let seg = &loaded.segments[0];
    assert_eq!((seg.vaddr, seg.memsz, seg.offset, seg.filesz, seg.flags),
               (0x400000, 128, 0, 120, 5));
    assert_eq!(loaded.bytes.len(), 120);

    let mut b = valid_elf();
    b[5] = 2;
    assert!(matches!(elfload::parse(b), Err(ElfError::NotLittleEndian)));

    let mut b = valid_elf();
    b[16..18].copy_from_slice(&3u16.to_le_bytes());
    assert!(matches!(elfload::parse(b), Err(ElfError::UnsupportedType)));

    let mut b = valid_elf();
    b[18..20].copy_from_slice(&0u16.to_le_bytes());
    assert!(matches!(elfload::parse(b), Err(ElfError::UnsupportedMachine)));

    let mut b = valid_elf();
    b[56..58].copy_from_slice(&10u16.to_le_bytes());
    assert!(matches!(elfload::parse(b), Err(ElfError::TruncatedProgramHeaders)));

    let mut b = valid_elf();
    b[64 + 8..64 + 16].copy_from_slice(&10_000u64.to_le_bytes());
    assert!(matches!(
        elfload::parse(b),
        Err(ElfError::SegmentOutOfRange { .. })
    ));

    let mut b = valid_elf();
    b[64..68].copy_from_slice(&2u32.to_le_bytes()); // PT_DYNAMIC, not LOAD
    assert!(matches!(elfload::parse(b), Err(ElfError::NoLoadSegments)));

    // Display strings for every variant.
    for e in [
        ElfError::BadMagic,
        ElfError::Not64Bit,
        ElfError::NotLittleEndian,
        ElfError::UnsupportedType,
        ElfError::UnsupportedMachine,
        ElfError::TruncatedHeader,
        ElfError::TruncatedProgramHeaders,
        ElfError::SegmentOutOfRange { off: 1, size: 2 },
        ElfError::NoLoadSegments,
        ElfError::NoEntrySymbol,
        ElfError::Io("boom".into()),
    ] {
        assert!(!format!("{e}").is_empty());
    }
}

// ------------------------------------------------------------ StaticMemoryMap

#[test]
fn static_memory_map_push_and_full() {
    assert_eq!((KIND_USABLE, KIND_RESERVED, KIND_ACPI_RECLAIM, KIND_ACPI_NVS, KIND_BAD),
               (1, 2, 3, 4, 5));
    let mut m = StaticMemoryMap::new();
    assert_eq!(m.count, 0);
    assert!(m.push(0x1000, 0x9000, KIND_USABLE));
    assert!(m.push(0xA000, 0x1000, KIND_RESERVED));
    assert_eq!(m.count, 2);
    assert_eq!(m.regions[0].base, 0x1000);
    assert_eq!(m.regions[1].kind, KIND_RESERVED);
    assert!(!m.as_ptr().is_null());
    for _ in 0..(MAX_ENTRIES - 2) {
        assert!(m.push(0, 0, KIND_USABLE));
    }
    assert_eq!(m.count, MAX_ENTRIES);
    assert!(!m.push(0, 0, KIND_USABLE));
    let d = StaticMemoryMap::default();
    assert_eq!(d.count, 0);
}
