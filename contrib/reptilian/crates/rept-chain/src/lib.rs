//! Reptilian chain primitives (1.2).
//!
//! This crate defines canonical, versioned transaction/block/receipt encodings
//! and structural validation. It is not a consensus engine, ledger, wallet,
//! networking stack, or production-ready chain implementation.

pub mod fork;

use rept_crypto::{
    ed25519_verify, secp256k1_verify_prehash, sha256, Hash32,
    merkle_root,
};
use serde::{Deserialize, Serialize};
use thiserror::Error;

pub const PROTOCOL_VERSION: u16 = 1;
pub const MAX_PAYLOAD_BYTES: usize = 128 * 1024;
pub const MAX_TRANSACTIONS_PER_BLOCK: usize = 10_000;
pub const MAX_RECEIPT_LOGS_PER_TX: usize = 1_024;
const TX_DOMAIN: &[u8] = b"REPT-TX-V1\0";
const BLOCK_DOMAIN: &[u8] = b"REPT-BLOCK-V1\0";
const RECEIPT_DOMAIN: &[u8] = b"REPT-RECEIPT-V1\0";
const ADDRESS_DOMAIN: &[u8] = b"REPT-ADDRESS-V1\0";

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
pub struct ChainId(pub u64);

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
pub struct Address(pub [u8; 20]);

impl Address {
    pub const ZERO: Self = Self([0; 20]);

    /// Derive an address from a public key using the Reptilian v1 address domain.
    pub fn from_public_key(public_key: &[u8]) -> Self {
        let mut bytes = Vec::with_capacity(ADDRESS_DOMAIN.len() + public_key.len());
        bytes.extend_from_slice(ADDRESS_DOMAIN);
        bytes.extend_from_slice(public_key);
        let digest = sha256(&bytes);
        let mut address = [0u8; 20];
        address.copy_from_slice(&digest[12..]);
        Self(address)
    }

    pub fn to_hex(self) -> String { hex_encode(&self.0) }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[repr(u8)]
pub enum SignatureScheme {
    Ed25519 = 1,
    Secp256k1 = 2,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Transaction {
    pub protocol_version: u16,
    pub chain_id: ChainId,
    pub nonce: u64,
    pub from: Address,
    pub to: Option<Address>,
    pub value: u128,
    pub gas_limit: u64,
    pub max_fee_per_gas: u128,
    pub payload: Vec<u8>,
    pub signature_scheme: SignatureScheme,
    pub public_key: Vec<u8>,
    pub signature: Vec<u8>,
}

#[derive(Debug, Error, PartialEq, Eq)]
pub enum ChainError {
    #[error("unsupported protocol version")]
    UnsupportedVersion,
    #[error("transaction belongs to a different chain")]
    WrongChain,
    #[error("payload exceeds protocol limit")]
    PayloadTooLarge,
    #[error("transaction count exceeds block limit")]
    TooManyTransactions,
    #[error("invalid public key or signature length")]
    InvalidKeyOrSignatureLength,
    #[error("sender address does not match public key")]
    SenderMismatch,
    #[error("transaction signature verification failed")]
    InvalidSignature,
    #[error("invalid transaction root")]
    InvalidTransactionRoot,
    #[error("invalid receipt root")]
    InvalidReceiptRoot,
    #[error("invalid block hash")]
    InvalidBlockHash,
    #[error("block does not extend expected parent")]
    ParentMismatch,
    #[error("receipt count does not match transaction count")]
    ReceiptCountMismatch,
    #[error("receipt log count exceeds protocol limit")]
    TooManyLogs,
    #[error("integer or length encoding overflow")]
    EncodingOverflow,
    #[error("malformed canonical data")]
    MalformedEncoding,
}

impl Transaction {
    /// Canonical signing bytes. Signature/public key are intentionally excluded.
    pub fn signing_bytes(&self) -> Result<Vec<u8>, ChainError> {
        self.validate_shape()?;
        let mut out = Vec::with_capacity(128 + self.payload.len());
        out.extend_from_slice(TX_DOMAIN);
        put_u16(&mut out, self.protocol_version);
        put_u64(&mut out, self.chain_id.0);
        put_u64(&mut out, self.nonce);
        out.extend_from_slice(&self.from.0);
        match self.to {
            Some(address) => { out.push(1); out.extend_from_slice(&address.0); }
            None => out.push(0),
        }
        put_u128(&mut out, self.value);
        put_u64(&mut out, self.gas_limit);
        put_u128(&mut out, self.max_fee_per_gas);
        put_bytes(&mut out, &self.payload)?;
        Ok(out)
    }

    pub fn signing_hash(&self) -> Result<Hash32, ChainError> {
        Ok(sha256(&self.signing_bytes()?))
    }

    /// Stable transaction identifier commits to signing bytes and signature envelope.
    pub fn id(&self) -> Result<Hash32, ChainError> {
        let mut out = self.signing_bytes()?;
        out.push(self.signature_scheme as u8);
        put_bytes(&mut out, &self.public_key)?;
        put_bytes(&mut out, &self.signature)?;
        Ok(sha256(&out))
    }

    pub fn validate_shape(&self) -> Result<(), ChainError> {
        if self.protocol_version != PROTOCOL_VERSION { return Err(ChainError::UnsupportedVersion); }
        if self.payload.len() > MAX_PAYLOAD_BYTES { return Err(ChainError::PayloadTooLarge); }
        Ok(())
    }

    pub fn verify(&self, expected_chain: ChainId) -> Result<(), ChainError> {
        self.validate_shape()?;
        if self.chain_id != expected_chain { return Err(ChainError::WrongChain); }
        if Address::from_public_key(&self.public_key) != self.from {
            return Err(ChainError::SenderMismatch);
        }
        let digest = self.signing_hash()?;
        let valid = match self.signature_scheme {
            SignatureScheme::Ed25519 => {
                if self.public_key.len() != 32 || self.signature.len() != 64 {
                    return Err(ChainError::InvalidKeyOrSignatureLength);
                }
                // Ed25519 verifies the canonical signing bytes, not the prehash.
                ed25519_verify(&self.public_key, &self.signing_bytes()?, &self.signature)
                    .map_err(|_| ChainError::InvalidSignature)?
            }
            SignatureScheme::Secp256k1 => {
                if self.public_key.len() != 33 || self.signature.len() != 64 {
                    return Err(ChainError::InvalidKeyOrSignatureLength);
                }
                secp256k1_verify_prehash(&self.public_key, &digest, &self.signature)
                    .map_err(|_| ChainError::InvalidSignature)?
            }
        };
        if valid { Ok(()) } else { Err(ChainError::InvalidSignature) }
    }

    /// Build an unsigned transaction template. Sign it with rept-crypto and
    /// populate public_key/signature; this keeps secret-key handling outside this crate.
    pub fn unsigned(
        chain_id: ChainId, nonce: u64, from: Address, to: Option<Address>,
        value: u128, gas_limit: u64, max_fee_per_gas: u128, payload: Vec<u8>,
        scheme: SignatureScheme,
    ) -> Self {
        Self {
            protocol_version: PROTOCOL_VERSION, chain_id, nonce, from, to, value,
            gas_limit, max_fee_per_gas, payload, signature_scheme: scheme,
            public_key: Vec::new(), signature: Vec::new(),
        }
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct BlockHeader {
    pub protocol_version: u16,
    pub chain_id: ChainId,
    pub height: u64,
    pub parent_hash: Hash32,
    pub transaction_root: Hash32,
    pub receipt_root: Hash32,
    pub state_root: Hash32,
    pub timestamp: u64,
    pub proposer: Address,
    pub extra_data: Vec<u8>,
}

impl BlockHeader {
    pub fn canonical_bytes(&self) -> Result<Vec<u8>, ChainError> {
        if self.protocol_version != PROTOCOL_VERSION { return Err(ChainError::UnsupportedVersion); }
        if self.extra_data.len() > 1024 { return Err(ChainError::PayloadTooLarge); }
        let mut out = Vec::with_capacity(256 + self.extra_data.len());
        out.extend_from_slice(BLOCK_DOMAIN);
        put_u16(&mut out, self.protocol_version);
        put_u64(&mut out, self.chain_id.0);
        put_u64(&mut out, self.height);
        out.extend_from_slice(&self.parent_hash);
        out.extend_from_slice(&self.transaction_root);
        out.extend_from_slice(&self.receipt_root);
        out.extend_from_slice(&self.state_root);
        put_u64(&mut out, self.timestamp);
        out.extend_from_slice(&self.proposer.0);
        put_bytes(&mut out, &self.extra_data)?;
        Ok(out)
    }

    pub fn hash(&self) -> Result<Hash32, ChainError> {
        Ok(sha256(&self.canonical_bytes()?))
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct ReceiptLog {
    pub address: Address,
    pub topics: Vec<Hash32>,
    pub data: Vec<u8>,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct TransactionReceipt {
    pub transaction_id: Hash32,
    pub success: bool,
    pub gas_used: u64,
    pub cumulative_gas_used: u64,
    pub logs: Vec<ReceiptLog>,
}

impl TransactionReceipt {
    pub fn canonical_bytes(&self) -> Result<Vec<u8>, ChainError> {
        if self.logs.len() > MAX_RECEIPT_LOGS_PER_TX { return Err(ChainError::TooManyLogs); }
        let mut out = Vec::new();
        out.extend_from_slice(RECEIPT_DOMAIN);
        out.extend_from_slice(&self.transaction_id);
        out.push(if self.success { 1 } else { 0 });
        put_u64(&mut out, self.gas_used);
        put_u64(&mut out, self.cumulative_gas_used);
        put_u32(&mut out, u32::try_from(self.logs.len()).map_err(|_| ChainError::EncodingOverflow)?);
        for log in &self.logs {
            out.extend_from_slice(&log.address.0);
            put_u32(&mut out, u32::try_from(log.topics.len()).map_err(|_| ChainError::EncodingOverflow)?);
            for topic in &log.topics { out.extend_from_slice(topic); }
            put_bytes(&mut out, &log.data)?;
        }
        Ok(out)
    }

    pub fn hash(&self) -> Result<Hash32, ChainError> {
        Ok(sha256(&self.canonical_bytes()?))
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Block {
    pub header: BlockHeader,
    pub transactions: Vec<Transaction>,
    pub receipts: Vec<TransactionReceipt>,
}

impl Block {
    pub fn transaction_root(&self) -> Result<Hash32, ChainError> {
        let mut leaves = Vec::with_capacity(self.transactions.len());
        for tx in &self.transactions {
            let mut leaf = tx.signing_bytes()?;
            leaf.push(tx.signature_scheme as u8);
            put_bytes(&mut leaf, &tx.public_key)?;
            put_bytes(&mut leaf, &tx.signature)?;
            leaves.push(leaf);
        }
        Ok(merkle_root(&leaves).unwrap_or_else(|| sha256(b"REPT-EMPTY-TX-ROOT-V1")))
    }

    pub fn receipt_root(&self) -> Result<Hash32, ChainError> {
        let mut leaves = Vec::with_capacity(self.receipts.len());
        for receipt in &self.receipts { leaves.push(receipt.canonical_bytes()?); }
        Ok(merkle_root(&leaves).unwrap_or_else(|| sha256(b"REPT-EMPTY-RECEIPT-ROOT-V1")))
    }

    pub fn validate_structure(&self, expected_chain: ChainId, expected_parent: Hash32) -> Result<(), ChainError> {
        if self.header.protocol_version != PROTOCOL_VERSION { return Err(ChainError::UnsupportedVersion); }
        if self.header.chain_id != expected_chain { return Err(ChainError::WrongChain); }
        if self.header.parent_hash != expected_parent { return Err(ChainError::ParentMismatch); }
        if self.transactions.len() > MAX_TRANSACTIONS_PER_BLOCK { return Err(ChainError::TooManyTransactions); }
        if self.transactions.len() != self.receipts.len() { return Err(ChainError::ReceiptCountMismatch); }
        if self.transaction_root()? != self.header.transaction_root { return Err(ChainError::InvalidTransactionRoot); }
        if self.receipt_root()? != self.header.receipt_root { return Err(ChainError::InvalidReceiptRoot); }
        for (tx, receipt) in self.transactions.iter().zip(&self.receipts) {
            tx.verify(expected_chain)?;
            if tx.id()? != receipt.transaction_id { return Err(ChainError::MalformedEncoding); }
        }
        Ok(())
    }

    pub fn hash(&self) -> Result<Hash32, ChainError> { self.header.hash() }
}

fn put_u16(out: &mut Vec<u8>, n: u16) { out.extend_from_slice(&n.to_be_bytes()); }
fn put_u32(out: &mut Vec<u8>, n: u32) { out.extend_from_slice(&n.to_be_bytes()); }
fn put_u64(out: &mut Vec<u8>, n: u64) { out.extend_from_slice(&n.to_be_bytes()); }
fn put_u128(out: &mut Vec<u8>, n: u128) { out.extend_from_slice(&n.to_be_bytes()); }
fn put_bytes(out: &mut Vec<u8>, bytes: &[u8]) -> Result<(), ChainError> {
    let len = u32::try_from(bytes.len()).map_err(|_| ChainError::EncodingOverflow)?;
    put_u32(out, len);
    out.extend_from_slice(bytes);
    Ok(())
}
fn hex_encode(bytes: &[u8]) -> String {
    const HEX: &[u8; 16] = b"0123456789abcdef";
    let mut out = String::with_capacity(bytes.len() * 2);
    for b in bytes { out.push(HEX[(b >> 4) as usize] as char); out.push(HEX[(b & 0xf) as usize] as char); }
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    use rept_crypto::{ed25519_public_key, ed25519_sign, secp256k1_public_key, secp256k1_sign_prehash};

    fn signed_ed_tx(chain: ChainId) -> Transaction {
        let secret = [7u8; 32];
        let public = ed25519_public_key(&secret).unwrap();
        let from = Address::from_public_key(&public);
        let mut tx = Transaction::unsigned(chain, 3, from, Some(Address([9;20])), 42, 50_000, 2, b"call".to_vec(), SignatureScheme::Ed25519);
        tx.public_key = public.to_vec();
        tx.signature = ed25519_sign(&secret, &tx.signing_bytes().unwrap()).unwrap().to_vec();
        tx
    }

    #[test]
    fn ed25519_transaction_verifies_and_chain_replay_is_rejected() {
        let tx = signed_ed_tx(ChainId(77));
        assert_eq!(tx.verify(ChainId(77)), Ok(()));
        assert_eq!(tx.verify(ChainId(78)), Err(ChainError::WrongChain));
        let mut tampered = tx.clone();
        tampered.value += 1;
        assert_eq!(tampered.verify(ChainId(77)), Err(ChainError::InvalidSignature));
    }

    #[test]
    fn secp256k1_transaction_verifies() {
        let secret = [1u8; 32];
        let public = secp256k1_public_key(&secret).unwrap();
        let from = Address::from_public_key(&public);
        let mut tx = Transaction::unsigned(ChainId(1), 0, from, None, 0, 21_000, 1, vec![], SignatureScheme::Secp256k1);
        tx.public_key = public.to_vec();
        let digest = tx.signing_hash().unwrap();
        tx.signature = secp256k1_sign_prehash(&secret, &digest).unwrap().to_vec();
        assert_eq!(tx.verify(ChainId(1)), Ok(()));
    }

    #[test]
    fn block_roots_and_parent_validation() {
        let tx = signed_ed_tx(ChainId(77));
        let receipt = TransactionReceipt {
            transaction_id: tx.id().unwrap(), success: true, gas_used: 21_000,
            cumulative_gas_used: 21_000, logs: vec![],
        };
        let mut block = Block {
            header: BlockHeader {
                protocol_version: PROTOCOL_VERSION, chain_id: ChainId(77), height: 1,
                parent_hash: [3;32], transaction_root: [0;32], receipt_root: [0;32],
                state_root: [0;32], timestamp: 1_800_000_000, proposer: Address([4;20]),
                extra_data: vec![],
            },
            transactions: vec![tx], receipts: vec![receipt],
        };
        block.header.transaction_root = block.transaction_root().unwrap();
        block.header.receipt_root = block.receipt_root().unwrap();
        assert_eq!(block.validate_structure(ChainId(77), [3;32]), Ok(()));
        assert_eq!(block.validate_structure(ChainId(77), [8;32]), Err(ChainError::ParentMismatch));
    }

    #[test]
    fn empty_roots_are_deterministic() {
        let block = Block {
            header: BlockHeader { protocol_version: 1, chain_id: ChainId(1), height: 0,
                parent_hash: [0;32], transaction_root: [0;32], receipt_root: [0;32],
                state_root: [0;32], timestamp: 0, proposer: Address::ZERO, extra_data: vec![] },
            transactions: vec![], receipts: vec![],
        };
        assert_eq!(block.transaction_root().unwrap(), block.transaction_root().unwrap());
        assert_eq!(block.receipt_root().unwrap(), block.receipt_root().unwrap());
    }

    #[test]
    fn payload_limit_is_enforced() {
        let mut tx = signed_ed_tx(ChainId(77));
        tx.payload = vec![0; MAX_PAYLOAD_BYTES + 1];
        assert_eq!(tx.validate_shape(), Err(ChainError::PayloadTooLarge));
    }
}
