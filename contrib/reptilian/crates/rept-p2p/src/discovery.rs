//! Bootstrap peer and peer-advertisement validation utilities.
use serde::{Deserialize, Serialize};
use std::{collections::BTreeSet, net::{IpAddr, SocketAddr}, path::Path};
use thiserror::Error;

pub const MAX_PEER_ADVERTISEMENTS: usize = 64;
pub const MAX_PEER_BOOK_BYTES: usize = 256 * 1024;

#[derive(Debug, Error)]
pub enum DiscoveryError {
    #[error("invalid bootstrap peer address")]
    InvalidAddress,
    #[error("peer advertisement list exceeds limit")]
    TooManyPeers,
    #[error("duplicate or invalid peer advertisement")]
    InvalidAdvertisement,
    #[error("peer book I/O: {0}")]
    Io(#[from] std::io::Error),
    #[error("peer book serialization: {0}")]
    Json(#[from] serde_json::Error),
    #[error("peer book exceeds size limit")]
    PeerBookTooLarge,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct PeerAdvertisement {
    pub node_id: [u8; 32],
    pub address: String,
    pub protocol_version: u16,
}

pub fn parse_bootstrap_address(value: &str) -> Result<SocketAddr, DiscoveryError> {
    let address: SocketAddr = value.parse().map_err(|_| DiscoveryError::InvalidAddress)?;
    if address.port() == 0 || address.ip().is_unspecified() || address.ip().is_multicast() {
        return Err(DiscoveryError::InvalidAddress);
    }
    Ok(address)
}

/// Validates peer-exchange data before it enters the local peer book.
/// Advertised addresses are hints, never proof of peer identity.
pub fn validate_peer_advertisements(
    peers: &[PeerAdvertisement],
    expected_protocol: u16,
) -> Result<Vec<PeerAdvertisement>, DiscoveryError> {
    if peers.len() > MAX_PEER_ADVERTISEMENTS { return Err(DiscoveryError::TooManyPeers); }
    let mut seen = BTreeSet::new();
    let mut accepted = Vec::new();
    for peer in peers {
        let socket = parse_bootstrap_address(&peer.address)?;
        if peer.protocol_version != expected_protocol || !seen.insert(peer.node_id) {
            return Err(DiscoveryError::InvalidAdvertisement);
        }
        // Avoid wildcard/multicast addresses; loopback remains valid for devnets.
        match socket.ip() {
            IpAddr::V4(ip) if ip.is_unspecified() || ip.is_multicast() => return Err(DiscoveryError::InvalidAdvertisement),
            IpAddr::V6(ip) if ip.is_unspecified() || ip.is_multicast() => return Err(DiscoveryError::InvalidAdvertisement),
            _ => {}
        }
        accepted.push(peer.clone());
    }
    Ok(accepted)
}

/// Load a bounded peer book. Callers must re-authenticate every peer on connect.
pub fn load_peer_book(path: impl AsRef<Path>) -> Result<Vec<PeerAdvertisement>, DiscoveryError> {
    let bytes = std::fs::read(path)?;
    if bytes.len() > MAX_PEER_BOOK_BYTES { return Err(DiscoveryError::PeerBookTooLarge); }
    let peers: Vec<PeerAdvertisement> = serde_json::from_slice(&bytes)?;
    validate_peer_advertisements(&peers, 1)
}

/// Atomically replace the peer-book file. This stores discovery hints only.
pub fn save_peer_book(
    path: impl AsRef<Path>,
    peers: &[PeerAdvertisement],
) -> Result<(), DiscoveryError> {
    let path = path.as_ref();
    let valid = validate_peer_advertisements(peers, 1)?;
    let bytes = serde_json::to_vec_pretty(&valid)?;
    if bytes.len() > MAX_PEER_BOOK_BYTES { return Err(DiscoveryError::PeerBookTooLarge); }
    let tmp = path.with_extension("tmp");
    std::fs::write(&tmp, &bytes)?;
    std::fs::rename(tmp, path)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn rejects_wildcard_and_zero_port() {
        assert!(parse_bootstrap_address("0.0.0.0:9000").is_err());
        assert!(parse_bootstrap_address("127.0.0.1:0").is_err());
        assert!(parse_bootstrap_address("127.0.0.1:9000").is_ok());
    }
    #[test]
    fn rejects_duplicate_node_ids() {
        let p = PeerAdvertisement { node_id:[1;32], address:"127.0.0.1:9000".into(), protocol_version:1 };
        assert!(validate_peer_advertisements(&[p.clone(), p], 1).is_err());
    }
}
