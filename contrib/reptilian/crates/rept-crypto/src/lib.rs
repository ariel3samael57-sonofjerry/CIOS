//! Cryptographic building blocks for Reptilian's blockchain roadmap.
//!
//! This crate deliberately exposes primitives, not wallet-file management or
//! transaction signing policy. Callers must protect secret key material.

pub mod address;

use thiserror::Error;

#[derive(Debug, Error, PartialEq, Eq)]
pub enum CryptoError {
    #[error("invalid Ed25519 secret key length (expected 32 bytes)")]
    InvalidEd25519Secret,
    #[error("invalid secp256k1 secret key")]
    InvalidSecp256k1Secret,
    #[error("invalid public key")]
    InvalidPublicKey,
    #[error("invalid signature")]
    InvalidSignature,
    #[error("invalid Merkle proof")]
    InvalidMerkleProof,
}

pub type Hash32 = [u8; 32];

pub mod abi;

/// SHA-256 digest.
pub fn sha256(data: &[u8]) -> Hash32 {
    use sha2::{Digest, Sha256};
    Sha256::digest(data).into()
}

/// Ethereum-compatible Keccak-256 (not standardized SHA3-256).
pub fn keccak256(data: &[u8]) -> Hash32 {
    use sha3::{Digest, Keccak256};
    Keccak256::digest(data).into()
}

/// BLAKE3 256-bit digest.
pub fn blake3_256(data: &[u8]) -> Hash32 {
    *blake3::hash(data).as_bytes()
}

/// Ed25519 public key derived from a 32-byte secret seed.
pub fn ed25519_public_key(secret: &[u8]) -> Result<[u8; 32], CryptoError> {
    let seed: [u8; 32] = secret.try_into().map_err(|_| CryptoError::InvalidEd25519Secret)?;
    let key = ed25519_dalek::SigningKey::from_bytes(&seed);
    Ok(key.verifying_key().to_bytes())
}

/// Ed25519 signature. The caller is responsible for secret-key custody.
pub fn ed25519_sign(secret: &[u8], message: &[u8]) -> Result<[u8; 64], CryptoError> {
    use ed25519_dalek::Signer;
    let seed: [u8; 32] = secret.try_into().map_err(|_| CryptoError::InvalidEd25519Secret)?;
    let key = ed25519_dalek::SigningKey::from_bytes(&seed);
    Ok(key.sign(message).to_bytes())
}

pub fn ed25519_verify(public: &[u8], message: &[u8], signature: &[u8]) -> Result<bool, CryptoError> {
    use ed25519_dalek::Verifier;
    let public: [u8; 32] = public.try_into().map_err(|_| CryptoError::InvalidPublicKey)?;
    let sig_bytes: [u8; 64] = signature.try_into().map_err(|_| CryptoError::InvalidSignature)?;
    let key = ed25519_dalek::VerifyingKey::from_bytes(&public).map_err(|_| CryptoError::InvalidPublicKey)?;
    let sig = ed25519_dalek::Signature::from_bytes(&sig_bytes);
    Ok(key.verify(message, &sig).is_ok())
}

/// Compressed SEC1 secp256k1 public key (33 bytes).
pub fn secp256k1_public_key(secret: &[u8]) -> Result<[u8; 33], CryptoError> {
    use k256::elliptic_curve::sec1::ToEncodedPoint;
    let key = k256::ecdsa::SigningKey::from_slice(secret).map_err(|_| CryptoError::InvalidSecp256k1Secret)?;
    let point = key.verifying_key().to_encoded_point(true);
    let mut out = [0u8; 33];
    out.copy_from_slice(point.as_bytes());
    Ok(out)
}

/// Deterministic RFC6979 ECDSA signature over a 32-byte prehash.
pub fn secp256k1_sign_prehash(secret: &[u8], digest: &Hash32) -> Result<[u8; 64], CryptoError> {
    use k256::ecdsa::signature::hazmat::PrehashSigner;
    let key = k256::ecdsa::SigningKey::from_slice(secret).map_err(|_| CryptoError::InvalidSecp256k1Secret)?;
    let sig: k256::ecdsa::Signature = key.sign_prehash(digest).map_err(|_| CryptoError::InvalidSignature)?;
    Ok(sig.to_bytes().into())
}

pub fn secp256k1_verify_prehash(public: &[u8], digest: &Hash32, signature: &[u8]) -> Result<bool, CryptoError> {
    use k256::ecdsa::signature::hazmat::PrehashVerifier;
    let key = k256::ecdsa::VerifyingKey::from_sec1_bytes(public).map_err(|_| CryptoError::InvalidPublicKey)?;
    let sig = k256::ecdsa::Signature::from_slice(signature).map_err(|_| CryptoError::InvalidSignature)?;
    Ok(key.verify_prehash(digest, &sig).is_ok())
}

/// Domain-separated Merkle leaf hash. Domain tags prevent leaf/node ambiguity.
pub fn merkle_leaf(data: &[u8]) -> Hash32 {
    let mut input = Vec::with_capacity(data.len() + 1);
    input.push(0x00);
    input.extend_from_slice(data);
    sha256(&input)
}

pub fn merkle_node(left: &Hash32, right: &Hash32) -> Hash32 {
    let mut input = [0u8; 65];
    input[0] = 0x01;
    input[1..33].copy_from_slice(left);
    input[33..].copy_from_slice(right);
    sha256(&input)
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct MerkleProof {
    pub leaf_index: usize,
    pub siblings: Vec<Option<Hash32>>,
}

/// Builds a binary Merkle root. Odd nodes are promoted unchanged.
pub fn merkle_root(leaves: &[Vec<u8>]) -> Option<Hash32> {
    if leaves.is_empty() { return None; }
    let mut level: Vec<Hash32> = leaves.iter().map(|x| merkle_leaf(x)).collect();
    while level.len() > 1 {
        let mut next = Vec::with_capacity((level.len() + 1) / 2);
        for pair in level.chunks(2) {
            next.push(if pair.len() == 2 { merkle_node(&pair[0], &pair[1]) } else { pair[0] });
        }
        level = next;
    }
    Some(level[0])
}

pub fn merkle_proof(leaves: &[Vec<u8>], leaf_index: usize) -> Option<MerkleProof> {
    if leaves.is_empty() || leaf_index >= leaves.len() { return None; }
    let mut index = leaf_index;
    let mut level: Vec<Hash32> = leaves.iter().map(|x| merkle_leaf(x)).collect();
    let mut siblings = Vec::new();
    while level.len() > 1 {
        let sibling = if index % 2 == 0 { index + 1 } else { index - 1 };
        siblings.push(if sibling < level.len() { Some(level[sibling]) } else { None });
        let mut next = Vec::with_capacity((level.len() + 1) / 2);
        for pair in level.chunks(2) {
            next.push(if pair.len() == 2 { merkle_node(&pair[0], &pair[1]) } else { pair[0] });
        }
        index /= 2;
        level = next;
    }
    Some(MerkleProof { leaf_index, siblings })
}

pub fn verify_merkle_proof(leaf: &[u8], proof: &MerkleProof, root: &Hash32) -> bool {
    let mut hash = merkle_leaf(leaf);
    let mut index = proof.leaf_index;
    for sibling in &proof.siblings {
        if let Some(sibling) = sibling {
            hash = if index % 2 == 0 { merkle_node(&hash, sibling) } else { merkle_node(sibling, &hash) };
        }
        index /= 2;
    }
    &hash == root
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn known_hash_vectors() {
        assert_eq!(hex::encode(sha256(b"abc")), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
        assert_eq!(hex::encode(keccak256(b"")), "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470");
        assert_eq!(hex::encode(blake3_256(b"")), "af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262");
    }

    #[test]
    fn ed25519_sign_verify_and_tamper() {
        let secret = [7u8; 32];
        let public = ed25519_public_key(&secret).unwrap();
        let sig = ed25519_sign(&secret, b"reptilian tx").unwrap();
        assert!(ed25519_verify(&public, b"reptilian tx", &sig).unwrap());
        assert!(!ed25519_verify(&public, b"changed", &sig).unwrap());
    }

    #[test]
    fn secp256k1_sign_verify() {
        let secret = [1u8; 32];
        let public = secp256k1_public_key(&secret).unwrap();
        let digest = sha256(b"reptilian tx");
        let sig = secp256k1_sign_prehash(&secret, &digest).unwrap();
        assert!(secp256k1_verify_prehash(&public, &digest, &sig).unwrap());
    }

    #[test]
    fn merkle_proofs_cover_odd_tree() {
        let leaves = vec![b"a".to_vec(), b"b".to_vec(), b"c".to_vec()];
        let root = merkle_root(&leaves).unwrap();
        for i in 0..leaves.len() {
            let proof = merkle_proof(&leaves, i).unwrap();
            assert!(verify_merkle_proof(&leaves[i], &proof, &root));
        }
        assert!(!verify_merkle_proof(b"x", &merkle_proof(&leaves, 0).unwrap(), &root));
    }

    #[test]
    fn empty_merkle_tree_has_no_root() { assert_eq!(merkle_root(&[]), None); }
}
