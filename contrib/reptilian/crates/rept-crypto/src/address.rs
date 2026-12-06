//! EIP-55 checksummed address validation (pure library, no network).
//!
//! An address is 20 bytes written as 40 hex digits, optionally prefixed
//! with `0x`. EIP-55 encodes a checksum in the letter case: hex letter `i`
//! is uppercase when nibble `i` of `keccak256(lowercase_hex)` is >= 8.
//!
//! * [`parse_address`] accepts all-lowercase / all-uppercase input (no
//!   checksum present) and mixed case only when the checksum matches.
//! * [`is_valid_checksum`] is strict: true only for a correctly
//!   checksummed mixed-case address.
//! * [`to_checksum_address`] renders bytes in EIP-55 form with `0x`.

use crate::keccak256;

/// Why an address string was rejected.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum AddressError {
    /// Not exactly 40 hex digits after the optional `0x` prefix.
    BadLength,
    /// A character outside `[0-9a-fA-F]`.
    NotHex,
    /// Mixed case whose letter case does not match the EIP-55 checksum.
    BadChecksum,
}

fn strip_prefix(addr: &str) -> &str {
    addr.strip_prefix("0x")
        .or_else(|| addr.strip_prefix("0X"))
        .unwrap_or(addr)
}

fn checksum_hex(lower_hex: &str) -> String {
    let hash = keccak256(lower_hex.as_bytes());
    lower_hex
        .chars()
        .enumerate()
        .map(|(i, c)| {
            let nibble = (hash[i / 2] >> if i % 2 == 0 { 4 } else { 0 }) & 0x0f;
            if c.is_ascii_alphabetic() && nibble >= 8 {
                c.to_ascii_uppercase()
            } else {
                c
            }
        })
        .collect()
}

/// EIP-55 string (with `0x`) for raw address bytes.
pub fn to_checksum_address(bytes: &[u8; 20]) -> String {
    format!("0x{}", checksum_hex(&hex::encode(bytes)))
}

/// Parse an address string into bytes, enforcing EIP-55 when mixed case.
pub fn parse_address(addr: &str) -> Result<[u8; 20], AddressError> {
    let body = strip_prefix(addr);
    if body.len() != 40 {
        return Err(AddressError::BadLength);
    }
    if !body.bytes().all(|b| b.is_ascii_hexdigit()) {
        return Err(AddressError::NotHex);
    }
    let lower = body.to_ascii_lowercase();
    let has_lower = body.bytes().any(|b| b.is_ascii_lowercase());
    let has_upper = body.bytes().any(|b| b.is_ascii_uppercase());
    if has_lower && has_upper && checksum_hex(&lower) != body {
        return Err(AddressError::BadChecksum);
    }
    let mut out = [0u8; 20];
    hex::decode_to_slice(&lower, &mut out).map_err(|_| AddressError::NotHex)?;
    Ok(out)
}

/// Strict check: a mixed-case address whose case matches EIP-55.
pub fn is_valid_checksum(addr: &str) -> bool {
    let body = strip_prefix(addr);
    body.len() == 40
        && body.bytes().all(|b| b.is_ascii_hexdigit())
        && checksum_hex(&body.to_ascii_lowercase()) == body
        && body.bytes().any(|b| b.is_ascii_alphabetic())
}

#[cfg(test)]
mod tests {
    use super::*;

    // Test vectors from the EIP-55 specification.
    const VECTORS: [&str; 8] = [
        "0x52908400098527886E0F7030069857D2E4169EE7",
        "0x8617E340B3D01FA5F11F306F4090FD50E238070D",
        "0xde709f2102306220921060314715629080e2fb77",
        "0x27b1fdb04752bbc536007a920d24acb045561c26",
        "0x5aAeb6053F3E94C9b9A09f33669435E7Ef1BeAed",
        "0xfB6916095ca1df60bB79Ce92cE3Ea74c37c5d359",
        "0xdbF03B407c01E7cD3CBea99509d93f8DDDC8C6FB",
        "0xD1220A0cf47c7B9Be7A2E6BA89F429762e7b9aDb",
    ];

    #[test]
    fn spec_vectors_round_trip() {
        for v in VECTORS {
            let bytes = parse_address(v).expect(v);
            assert_eq!(to_checksum_address(&bytes), v, "render {v}");
        }
    }

    #[test]
    fn mixed_case_vectors_are_strictly_valid() {
        for v in &VECTORS[4..] {
            assert!(is_valid_checksum(v), "{v}");
        }
    }

    #[test]
    fn single_flipped_letter_is_rejected() {
        let v = VECTORS[4];
        let flipped: String = v
            .char_indices()
            .map(|(i, c)| if i == 3 { c.to_ascii_uppercase() } else { c })
            .collect();
        assert_ne!(flipped, v);
        assert_eq!(parse_address(&flipped), Err(AddressError::BadChecksum));
        assert!(!is_valid_checksum(&flipped));
    }

    #[test]
    fn uniform_case_parses_but_is_not_strictly_checksummed() {
        let lower = VECTORS[4].to_ascii_lowercase();
        let upper = format!("0x{}", VECTORS[4][2..].to_ascii_uppercase());
        assert_eq!(parse_address(&lower), parse_address(VECTORS[4]));
        assert_eq!(parse_address(&upper), parse_address(VECTORS[4]));
        assert!(!is_valid_checksum(&lower));
        assert!(!is_valid_checksum(&upper));
    }

    #[test]
    fn prefix_is_optional_and_bad_input_rejected() {
        assert!(parse_address(&VECTORS[4][2..]).is_ok());
        assert_eq!(parse_address("0x1234"), Err(AddressError::BadLength));
        assert_eq!(
            parse_address("0xZZ908400098527886E0F7030069857D2E4169EE7"),
            Err(AddressError::NotHex)
        );
        assert_eq!(parse_address(""), Err(AddressError::BadLength));
        assert!(!is_valid_checksum(
            "0x0000000000000000000000000000000000000000"
        ));
    }
}
