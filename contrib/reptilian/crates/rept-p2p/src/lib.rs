//! Reptilian 1.6.0 peer protocol foundation.
//!
//! This crate implements signed peer identity handshakes, bounded message
//! framing, and a small in-memory peer book. It does NOT implement an encrypted
//! network transport. Deployments must place this protocol over an authenticated
//! encrypted transport (the planned QUIC/TLS adapter) before using real networks.

pub mod secure;
pub mod discovery;
use rept_crypto::{ed25519_public_key, ed25519_sign, ed25519_verify, sha256};
use serde::{Deserialize, Serialize};
use std::{collections::BTreeMap, io::{self, Read, Write}};
use thiserror::Error;

pub const P2P_PROTOCOL_VERSION: u16 = 1;
pub const MAX_FRAME_BYTES: usize = 2 * 1024 * 1024;
pub const MAX_CAPABILITIES: usize = 32;
pub const MAX_CAPABILITY_BYTES: usize = 64;
const NODE_ID_DOMAIN: &[u8] = b"REPT-P2P-NODE-ID-V1\0";
const HELLO_DOMAIN: &[u8] = b"REPT-P2P-HELLO-V1\0";

#[derive(Debug, Error)]
pub enum P2pError {
    #[error("invalid identity seed")]
    InvalidSeed,
    #[error("invalid peer public key or signature")]
    InvalidSignature,
    #[error("peer identity does not match its public key")]
    IdentityMismatch,
    #[error("unsupported P2P protocol version")]
    UnsupportedVersion,
    #[error("network or genesis mismatch")]
    WrongNetwork,
    #[error("invalid or oversized capability list")]
    InvalidCapabilities,
    #[error("frame exceeds configured maximum")]
    FrameTooLarge,
    #[error("malformed frame")]
    MalformedFrame,
    #[error("peer is already known")]
    DuplicatePeer,
    #[error("peer book capacity reached")]
    PeerBookFull,
    #[error("I/O error: {0}")]
    Io(#[from] io::Error),
    #[error("serialization error: {0}")]
    Serialization(#[from] serde_json::Error),
}

pub type NodeId = [u8; 32];

/// Identity derived from a 32-byte Ed25519 seed. The caller owns seed custody.
#[derive(Clone)]
pub struct PeerIdentity { seed: [u8; 32], public_key: [u8; 32], node_id: NodeId }
impl PeerIdentity {
    pub fn from_seed(seed: [u8; 32]) -> Result<Self, P2pError> {
        let public_key = ed25519_public_key(&seed).map_err(|_| P2pError::InvalidSeed)?;
        let mut material = Vec::with_capacity(NODE_ID_DOMAIN.len() + public_key.len());
        material.extend_from_slice(NODE_ID_DOMAIN);
        material.extend_from_slice(&public_key);
        let node_id = sha256(&material);
        Ok(Self { seed, public_key, node_id })
    }
    pub fn public_key(&self) -> [u8; 32] { self.public_key }
    pub fn node_id(&self) -> NodeId { self.node_id }
    fn sign(&self, bytes: &[u8]) -> Result<[u8; 64], P2pError> {
        ed25519_sign(&self.seed, bytes).map_err(|_| P2pError::InvalidSeed)
    }
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct PeerHello {
    pub protocol_version: u16,
    pub network_id: u64,
    pub genesis_hash: [u8; 32],
    pub node_id: NodeId,
    pub public_key: [u8; 32],
    /// Fresh challenge supplied by the remote side; verifier must enforce freshness.
    pub challenge: [u8; 32],
    pub best_height: u64,
    pub capabilities: Vec<String>,
    pub signature: Vec<u8>,
}
impl PeerHello {
    pub fn create(identity: &PeerIdentity, network_id: u64, genesis_hash: [u8; 32],
                  challenge: [u8; 32], best_height: u64, mut capabilities: Vec<String>)
                  -> Result<Self, P2pError> {
        capabilities.sort();
        capabilities.dedup();
        validate_capabilities(&capabilities)?;
        let mut hello = Self { protocol_version: P2P_PROTOCOL_VERSION, network_id,
            genesis_hash, node_id: identity.node_id(), public_key: identity.public_key(),
            challenge, best_height, capabilities, signature: Vec::new() };
        hello.signature = identity.sign(&hello.signing_bytes()?)?.to_vec();
        Ok(hello)
    }
    pub fn signing_bytes(&self) -> Result<Vec<u8>, P2pError> {
        validate_capabilities(&self.capabilities)?;
        let mut out = Vec::new();
        out.extend_from_slice(HELLO_DOMAIN);
        out.extend_from_slice(&self.protocol_version.to_be_bytes());
        out.extend_from_slice(&self.network_id.to_be_bytes());
        out.extend_from_slice(&self.genesis_hash);
        out.extend_from_slice(&self.node_id);
        out.extend_from_slice(&self.public_key);
        out.extend_from_slice(&self.challenge);
        out.extend_from_slice(&self.best_height.to_be_bytes());
        out.extend_from_slice(&(self.capabilities.len() as u16).to_be_bytes());
        for capability in &self.capabilities {
            let bytes = capability.as_bytes();
            out.push(bytes.len() as u8);
            out.extend_from_slice(bytes);
        }
        Ok(out)
    }
    pub fn verify(&self, expected_network: u64, expected_genesis: [u8; 32],
                  expected_challenge: [u8; 32]) -> Result<(), P2pError> {
        if self.protocol_version != P2P_PROTOCOL_VERSION { return Err(P2pError::UnsupportedVersion); }
        if self.network_id != expected_network || self.genesis_hash != expected_genesis
            || self.challenge != expected_challenge { return Err(P2pError::WrongNetwork); }
        let mut material = Vec::with_capacity(NODE_ID_DOMAIN.len() + 32);
        material.extend_from_slice(NODE_ID_DOMAIN);
        material.extend_from_slice(&self.public_key);
        if sha256(&material) != self.node_id { return Err(P2pError::IdentityMismatch); }
        let bytes = self.signing_bytes()?;
        if !ed25519_verify(&self.public_key, &bytes, &self.signature)
            .map_err(|_| P2pError::InvalidSignature)? { return Err(P2pError::InvalidSignature); }
        Ok(())
    }
}

fn validate_capabilities(values: &[String]) -> Result<(), P2pError> {
    if values.len() > MAX_CAPABILITIES || values.iter().any(|v| v.is_empty()
        || v.len() > MAX_CAPABILITY_BYTES || !v.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-' || b == b'_')) {
        return Err(P2pError::InvalidCapabilities);
    }
    if values.windows(2).any(|w| w[0] >= w[1]) { return Err(P2pError::InvalidCapabilities); }
    Ok(())
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub enum MessageType { StatusRequest, StatusResponse, PeerListRequest, PeerList,
    GetHeaders, Headers, GetBlocks, Blocks, NewTransaction, GetTransactions,
    Transactions, Proposal, Prevote, Precommit, Commit }
#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct P2pEnvelope {
    pub protocol_version: u16,
    pub message_id: u64,
    pub request_id: Option<u64>,
    pub message_type: MessageType,
    pub payload: Vec<u8>,
}
impl P2pEnvelope {
    pub fn validate(&self) -> Result<(), P2pError> {
        if self.protocol_version != P2P_PROTOCOL_VERSION { return Err(P2pError::UnsupportedVersion); }
        if self.payload.len() > MAX_FRAME_BYTES { return Err(P2pError::FrameTooLarge); }
        Ok(())
    }
}

/// Writes a length-prefixed JSON envelope. JSON is transport framing only;
/// consensus-critical objects must retain their own canonical encodings.
pub fn write_frame<W: Write>(writer: &mut W, message: &P2pEnvelope) -> Result<(), P2pError> {
    message.validate()?;
    let body = serde_json::to_vec(message)?;
    if body.len() > MAX_FRAME_BYTES { return Err(P2pError::FrameTooLarge); }
    writer.write_all(&(body.len() as u32).to_be_bytes())?;
    writer.write_all(&body)?;
    Ok(())
}

pub fn read_frame<R: Read>(reader: &mut R) -> Result<P2pEnvelope, P2pError> {
    let mut length = [0u8; 4];
    reader.read_exact(&mut length)?;
    let length = u32::from_be_bytes(length) as usize;
    if length == 0 || length > MAX_FRAME_BYTES { return Err(P2pError::FrameTooLarge); }
    let mut body = vec![0u8; length];
    reader.read_exact(&mut body)?;
    let message: P2pEnvelope = serde_json::from_slice(&body).map_err(|_| P2pError::MalformedFrame)?;
    message.validate()?;
    Ok(message)
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct PeerRecord { pub node_id: NodeId, pub address: String, pub last_seen_unix: u64,
    pub best_height: u64, pub failures: u32 }
#[derive(Debug, Clone)]
pub struct PeerBook { capacity: usize, peers: BTreeMap<NodeId, PeerRecord> }
impl PeerBook {
    pub fn new(capacity: usize) -> Self { Self { capacity, peers: BTreeMap::new() } }
    pub fn insert(&mut self, peer: PeerRecord) -> Result<(), P2pError> {
        if self.peers.contains_key(&peer.node_id) { return Err(P2pError::DuplicatePeer); }
        if self.peers.len() >= self.capacity { return Err(P2pError::PeerBookFull); }
        self.peers.insert(peer.node_id, peer); Ok(())
    }
    pub fn get(&self, id: &NodeId) -> Option<&PeerRecord> { self.peers.get(id) }
    pub fn remove(&mut self, id: &NodeId) -> Option<PeerRecord> { self.peers.remove(id) }
    pub fn len(&self) -> usize { self.peers.len() }
    pub fn is_empty(&self) -> bool { self.peers.is_empty() }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn hello_authenticates_identity_network_and_challenge() {
        let id = PeerIdentity::from_seed([9; 32]).unwrap();
        let genesis = [3; 32]; let challenge = [4; 32];
        let hello = PeerHello::create(&id, 1337, genesis, challenge, 12,
            vec!["blocks".into(), "status".into()]).unwrap();
        assert!(hello.verify(1337, genesis, challenge).is_ok());
        assert!(hello.verify(1338, genesis, challenge).is_err());
        assert!(hello.verify(1337, genesis, [5; 32]).is_err());
        let mut tampered = hello.clone(); tampered.best_height += 1;
        assert!(tampered.verify(1337, genesis, challenge).is_err());
    }
    #[test]
    fn frame_round_trip_and_size_guard() {
        let msg = P2pEnvelope { protocol_version: 1, message_id: 7, request_id: Some(2),
            message_type: MessageType::StatusRequest, payload: vec![1,2,3] };
        let mut bytes = Vec::new(); write_frame(&mut bytes, &msg).unwrap();
        assert_eq!(read_frame(&mut bytes.as_slice()).unwrap(), msg);
        let mut oversized = (MAX_FRAME_BYTES as u32 + 1).to_be_bytes().to_vec();
        assert!(read_frame(&mut oversized.as_slice()).is_err());
    }
    #[test]
    fn peer_book_enforces_capacity_and_duplicates() {
        let mut book = PeerBook::new(1);
        let p = PeerRecord { node_id:[1;32], address:"127.0.0.1:9000".into(), last_seen_unix:0, best_height:0, failures:0 };
        book.insert(p.clone()).unwrap();
        assert!(book.insert(p.clone()).is_err());
        assert!(book.insert(PeerRecord { node_id:[2;32], ..p }).is_err());
    }
}
