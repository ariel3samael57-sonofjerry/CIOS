//! Solidity ABI encode/decode subset (pure library, offline).
//!
//! Supported types: `address`, `uint256`, `bool`, `bytes32`, `bytes`,
//! `string`, and static arrays `T[N]` of any supported type. Dynamic values
//! use the standard head/tail layout with 32-byte offsets, so output matches
//! `abi.encode(...)` for these types. [`selector`] gives the 4-byte function
//! selector `keccak256(signature)[..4]`. No network, no keys, no signing.

use crate::keccak256;

/// ABI type descriptor.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum AbiType {
    Address,
    Uint256,
    Bool,
    Bytes32,
    Bytes,
    String,
    FixedArray(Box<AbiType>, usize),
}

/// ABI value. `Uint256` is big-endian 32 bytes.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum AbiValue {
    Address([u8; 20]),
    Uint256([u8; 32]),
    Bool(bool),
    Bytes32([u8; 32]),
    Bytes(Vec<u8>),
    String(String),
    FixedArray(Vec<AbiValue>),
}

/// Encode/decode failure.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum AbiError {
    TypeMismatch,
    ArityMismatch,
    Truncated,
    BadOffset,
    NonCanonical,
    InvalidUtf8,
}

impl AbiValue {
    /// `uint256` from a `u128`.
    pub fn uint(v: u128) -> Self {
        let mut w = [0u8; 32];
        w[16..].copy_from_slice(&v.to_be_bytes());
        AbiValue::Uint256(w)
    }
}

impl AbiType {
    /// True when the encoding has a dynamic (offset-addressed) tail.
    pub fn is_dynamic(&self) -> bool {
        match self {
            AbiType::Bytes | AbiType::String => true,
            AbiType::FixedArray(inner, _) => inner.is_dynamic(),
            _ => false,
        }
    }

    /// Size in bytes this type occupies in the head.
    fn head_size(&self) -> usize {
        match self {
            AbiType::FixedArray(inner, n) if !self.is_dynamic() => inner.head_size() * n,
            _ => 32,
        }
    }

    /// Canonical type string, e.g. `uint256[2]`.
    pub fn canonical(&self) -> String {
        match self {
            AbiType::Address => "address".into(),
            AbiType::Uint256 => "uint256".into(),
            AbiType::Bool => "bool".into(),
            AbiType::Bytes32 => "bytes32".into(),
            AbiType::Bytes => "bytes".into(),
            AbiType::String => "string".into(),
            AbiType::FixedArray(inner, n) => format!("{}[{n}]", inner.canonical()),
        }
    }
}

/// 4-byte function selector for a canonical signature like `transfer(address,uint256)`.
pub fn selector(signature: &str) -> [u8; 4] {
    let h = keccak256(signature.as_bytes());
    [h[0], h[1], h[2], h[3]]
}

fn word_usize(n: usize) -> [u8; 32] {
    AbiValue::uint(n as u128).as_word()
}

impl AbiValue {
    fn as_word(&self) -> [u8; 32] {
        match self {
            AbiValue::Uint256(w) => *w,
            _ => unreachable!("as_word only used for uint"),
        }
    }
}

fn pad32(data: &[u8]) -> Vec<u8> {
    let mut out = data.to_vec();
    out.resize(data.len().div_ceil(32) * 32, 0);
    out
}

fn encode_one(ty: &AbiType, v: &AbiValue) -> Result<Vec<u8>, AbiError> {
    match (ty, v) {
        (AbiType::Address, AbiValue::Address(a)) => {
            let mut w = vec![0u8; 32];
            w[12..].copy_from_slice(a);
            Ok(w)
        }
        (AbiType::Uint256, AbiValue::Uint256(w)) | (AbiType::Bytes32, AbiValue::Bytes32(w)) => {
            Ok(w.to_vec())
        }
        (AbiType::Bool, AbiValue::Bool(b)) => {
            let mut w = vec![0u8; 32];
            w[31] = u8::from(*b);
            Ok(w)
        }
        (AbiType::Bytes, AbiValue::Bytes(b)) => {
            let mut out = word_usize(b.len()).to_vec();
            out.extend(pad32(b));
            Ok(out)
        }
        (AbiType::String, AbiValue::String(s)) => {
            encode_one(&AbiType::Bytes, &AbiValue::Bytes(s.as_bytes().to_vec()))
        }
        (AbiType::FixedArray(inner, n), AbiValue::FixedArray(items)) => {
            if items.len() != *n {
                return Err(AbiError::ArityMismatch);
            }
            let types = vec![(**inner).clone(); *n];
            encode(&types, items)
        }
        _ => Err(AbiError::TypeMismatch),
    }
}

/// `abi.encode(values...)` for the given types (a tuple encoding).
pub fn encode(types: &[AbiType], values: &[AbiValue]) -> Result<Vec<u8>, AbiError> {
    if types.len() != values.len() {
        return Err(AbiError::ArityMismatch);
    }
    let head_len: usize = types.iter().map(AbiType::head_size).sum();
    let mut head = Vec::with_capacity(head_len);
    let mut tail = Vec::new();
    for (ty, v) in types.iter().zip(values) {
        let enc = encode_one(ty, v)?;
        if ty.is_dynamic() {
            head.extend(word_usize(head_len + tail.len()));
            tail.extend(enc);
        } else {
            head.extend(enc);
        }
    }
    head.extend(tail);
    Ok(head)
}

/// Selector followed by encoded arguments (calldata).
pub fn encode_call(
    signature: &str,
    types: &[AbiType],
    values: &[AbiValue],
) -> Result<Vec<u8>, AbiError> {
    let mut out = selector(signature).to_vec();
    out.extend(encode(types, values)?);
    Ok(out)
}

fn word(data: &[u8], at: usize) -> Result<&[u8], AbiError> {
    data.get(at..at.checked_add(32).ok_or(AbiError::Truncated)?)
        .ok_or(AbiError::Truncated)
}

fn read_usize(data: &[u8], at: usize) -> Result<usize, AbiError> {
    let w = word(data, at)?;
    if w[..24].iter().any(|&b| b != 0) {
        return Err(AbiError::BadOffset);
    }
    let mut b = [0u8; 8];
    b.copy_from_slice(&w[24..]);
    usize::try_from(u64::from_be_bytes(b)).map_err(|_| AbiError::BadOffset)
}

fn decode_one(ty: &AbiType, data: &[u8], at: usize) -> Result<AbiValue, AbiError> {
    match ty {
        AbiType::Address => {
            let w = word(data, at)?;
            if w[..12].iter().any(|&b| b != 0) {
                return Err(AbiError::NonCanonical);
            }
            let mut a = [0u8; 20];
            a.copy_from_slice(&w[12..]);
            Ok(AbiValue::Address(a))
        }
        AbiType::Uint256 | AbiType::Bytes32 => {
            let mut w = [0u8; 32];
            w.copy_from_slice(word(data, at)?);
            Ok(if *ty == AbiType::Uint256 {
                AbiValue::Uint256(w)
            } else {
                AbiValue::Bytes32(w)
            })
        }
        AbiType::Bool => {
            let w = word(data, at)?;
            if w[..31].iter().any(|&b| b != 0) || w[31] > 1 {
                return Err(AbiError::NonCanonical);
            }
            Ok(AbiValue::Bool(w[31] == 1))
        }
        AbiType::Bytes | AbiType::String => {
            let len = read_usize(data, at)?;
            let start = at + 32;
            let bytes = data
                .get(start..start.checked_add(len).ok_or(AbiError::Truncated)?)
                .ok_or(AbiError::Truncated)?
                .to_vec();
            if *ty == AbiType::Bytes {
                Ok(AbiValue::Bytes(bytes))
            } else {
                String::from_utf8(bytes)
                    .map(AbiValue::String)
                    .map_err(|_| AbiError::InvalidUtf8)
            }
        }
        AbiType::FixedArray(inner, n) => {
            let types = vec![(**inner).clone(); *n];
            decode_at(&types, data, at).map(AbiValue::FixedArray)
        }
    }
}

fn decode_at(types: &[AbiType], data: &[u8], base: usize) -> Result<Vec<AbiValue>, AbiError> {
    let mut out = Vec::with_capacity(types.len());
    let mut pos = base;
    for ty in types {
        if ty.is_dynamic() {
            let off = read_usize(data, pos)?;
            let target = base.checked_add(off).ok_or(AbiError::BadOffset)?;
            if target > data.len() {
                return Err(AbiError::BadOffset);
            }
            out.push(decode_one(ty, data, target)?);
            pos += 32;
        } else {
            out.push(decode_one(ty, data, pos)?);
            pos += ty.head_size();
        }
    }
    Ok(out)
}

/// Decode `abi.encode` output for the given types.
pub fn decode(types: &[AbiType], data: &[u8]) -> Result<Vec<AbiValue>, AbiError> {
    decode_at(types, data, 0)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn h(s: &str) -> Vec<u8> {
        hex::decode(s).unwrap()
    }

    #[test]
    fn selector_known_values() {
        assert_eq!(
            selector("transfer(address,uint256)"),
            [0xa9, 0x05, 0x9c, 0xbb]
        );
        assert_eq!(selector("balanceOf(address)"), [0x70, 0xa0, 0x82, 0x31]);
    }

    #[test]
    fn static_tuple_matches_reference() {
        // abi.encode(address(0x...01), uint256(42), true)
        let mut a = [0u8; 20];
        a[19] = 1;
        let enc = encode(
            &[AbiType::Address, AbiType::Uint256, AbiType::Bool],
            &[
                AbiValue::Address(a),
                AbiValue::uint(42),
                AbiValue::Bool(true),
            ],
        )
        .unwrap();
        let want = format!("{:0>64}{:0>64}{:0>64}", "1", "2a", "1");
        assert_eq!(hex::encode(&enc), want);
    }

    #[test]
    fn dynamic_string_matches_solidity_docs() {
        // abi.encode(uint256(0x123), "Hello, world!") from the Solidity ABI spec style.
        let enc = encode(
            &[AbiType::Uint256, AbiType::String],
            &[
                AbiValue::uint(0x123),
                AbiValue::String("Hello, world!".into()),
            ],
        )
        .unwrap();
        let want = h(concat!(
            "0000000000000000000000000000000000000000000000000000000000000123",
            "0000000000000000000000000000000000000000000000000000000000000040",
            "000000000000000000000000000000000000000000000000000000000000000d",
            "48656c6c6f2c20776f726c642100000000000000000000000000000000000000",
        ));
        assert_eq!(enc, want);
    }

    #[test]
    fn round_trip_mixed_types() {
        let types = vec![
            AbiType::FixedArray(Box::new(AbiType::Uint256), 2),
            AbiType::Bytes,
            AbiType::Bytes32,
            AbiType::FixedArray(Box::new(AbiType::String), 2),
        ];
        let values = vec![
            AbiValue::FixedArray(vec![AbiValue::uint(1), AbiValue::uint(u128::MAX)]),
            AbiValue::Bytes((0u8..70).collect()),
            AbiValue::Bytes32([7u8; 32]),
            AbiValue::FixedArray(vec![
                AbiValue::String("a".into()),
                AbiValue::String(String::new()),
            ]),
        ];
        let enc = encode(&types, &values).unwrap();
        assert_eq!(enc.len() % 32, 0);
        // uint256[2] is static and inlined: 64 bytes of head before the first offset.
        assert_eq!(read_usize(&enc, 64).unwrap(), 2 * 32 + 32 + 32 + 32);
        assert_eq!(decode(&types, &enc).unwrap(), values);
    }

    #[test]
    fn encode_call_prefixes_selector() {
        let cd = encode_call(
            "balanceOf(address)",
            &[AbiType::Address],
            &[AbiValue::Address([0xab; 20])],
        )
        .unwrap();
        assert_eq!(cd.len(), 4 + 32);
        assert_eq!(&cd[..4], &[0x70, 0xa0, 0x82, 0x31]);
    }

    #[test]
    fn errors_are_reported() {
        assert_eq!(encode(&[AbiType::Bool], &[]), Err(AbiError::ArityMismatch));
        assert_eq!(
            encode(&[AbiType::Bool], &[AbiValue::uint(1)]),
            Err(AbiError::TypeMismatch)
        );
        assert_eq!(
            decode(&[AbiType::Uint256], &[0u8; 31]),
            Err(AbiError::Truncated)
        );
        let mut bad_bool = vec![0u8; 32];
        bad_bool[31] = 2;
        assert_eq!(
            decode(&[AbiType::Bool], &bad_bool),
            Err(AbiError::NonCanonical)
        );
        let mut bad_off = vec![0u8; 32];
        bad_off[31] = 0xff;
        assert_eq!(
            decode(&[AbiType::Bytes], &bad_off),
            Err(AbiError::BadOffset)
        );
        assert_eq!(
            AbiType::FixedArray(Box::new(AbiType::Address), 3).canonical(),
            "address[3]"
        );
    }
}
