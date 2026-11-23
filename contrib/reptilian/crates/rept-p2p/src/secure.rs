//! Authenticated encrypted peer transport using Noise_XX_25519_ChaChaPoly_SHA256.
//! This first secure transport adapter uses blocking TCP streams. It is a testnet
//! foundation; QUIC/async multiplexing is intentionally deferred to a later patch.

use rand::{rngs::OsRng, RngCore};
use snow::{params::NoiseParams, Builder, TransportState};
use x25519_dalek::{PublicKey, StaticSecret};
use std::{
    fs::{self, OpenOptions},
    io::{self, Read, Write},
    net::{SocketAddr, TcpStream},
    path::Path,
    time::Duration,
};
use thiserror::Error;

const NOISE_PATTERN: &str = "Noise_XX_25519_ChaChaPoly_SHA256";
const MAX_HANDSHAKE_FRAME: usize = 4096;
const MAX_TRANSPORT_FRAME: usize = 2 * 1024 * 1024;
const NODE_DOMAIN: &[u8] = b"REPT-NOISE-NODE-ID-V1\0";

#[derive(Debug, Error)]
pub enum SecureTransportError {
    #[error("I/O: {0}")]
    Io(#[from] io::Error),
    #[error("Noise protocol: {0}")]
    Noise(#[from] snow::Error),
    #[error("invalid or oversized frame")]
    InvalidFrame,
    #[error("peer identity is not in the allow-list")]
    UntrustedPeer,
    #[error("invalid private key file")]
    InvalidKeyFile,
    #[error("invalid peer address")]
    InvalidAddress,
}

/// Persistent X25519 static identity used by the Noise handshake.
/// Keep this key separate from transaction and validator signing keys.
pub struct NoiseIdentity {
    private_key: [u8; 32],
    public_key: [u8; 32],
    node_id: [u8; 32],
}
impl NoiseIdentity {
    pub fn load_or_create(path: impl AsRef<Path>) -> Result<Self, SecureTransportError> {
        let path = path.as_ref();
        if let Some(parent) = path.parent() { fs::create_dir_all(parent)?; }
        let key = if path.exists() {
            let bytes = fs::read(path)?;
            if bytes.len() != 32 { return Err(SecureTransportError::InvalidKeyFile); }
            let mut key = [0u8; 32]; key.copy_from_slice(&bytes); key
        } else {
            let mut key = [0u8; 32];
            OsRng.fill_bytes(&mut key);
            let mut options = OpenOptions::new();
            options.write(true).create_new(true);
            #[cfg(unix)] {
                use std::os::unix::fs::OpenOptionsExt;
                options.mode(0o600);
            }
            let mut file = options.open(path)?;
            file.write_all(&key)?;
            file.sync_all()?;
            key
        };
        Self::from_private_key(key)
    }
    pub fn from_private_key(private_key: [u8; 32]) -> Result<Self, SecureTransportError> {
        let secret = StaticSecret::from(private_key);
        let public_key = PublicKey::from(&secret).to_bytes();
        let mut input = Vec::with_capacity(NODE_DOMAIN.len() + 32);
        input.extend_from_slice(NODE_DOMAIN);
        input.extend_from_slice(&public_key);
        let node_id = rept_crypto::sha256(&input);
        Ok(Self { private_key, public_key, node_id })
    }
    pub fn public_key(&self) -> [u8; 32] { self.public_key }
    pub fn node_id(&self) -> [u8; 32] { self.node_id }
    fn builder(&self) -> Result<snow::HandshakeState, SecureTransportError> {
        let params: NoiseParams = NOISE_PATTERN.parse().expect("static Noise pattern");
        Ok(Builder::new(params).local_private_key(&self.private_key).build_initiator()?)
    }
    fn responder_builder(&self) -> Result<snow::HandshakeState, SecureTransportError> {
        let params: NoiseParams = NOISE_PATTERN.parse().expect("static Noise pattern");
        Ok(Builder::new(params).local_private_key(&self.private_key).build_responder()?)
    }
}

pub struct SecurePeer {
    stream: TcpStream,
    transport: TransportState,
    remote_static: [u8; 32],
    remote_node_id: [u8; 32],
}
impl SecurePeer {
    pub fn remote_static_key(&self) -> [u8; 32] { self.remote_static }
    pub fn remote_node_id(&self) -> [u8; 32] { self.remote_node_id }
    pub fn send(&mut self, plaintext: &[u8]) -> Result<(), SecureTransportError> {
        if plaintext.len() > MAX_TRANSPORT_FRAME { return Err(SecureTransportError::InvalidFrame); }
        let mut ciphertext = vec![0u8; plaintext.len() + 128];
        let n = self.transport.write_message(plaintext, &mut ciphertext)?;
        write_frame(&mut self.stream, &ciphertext[..n], MAX_TRANSPORT_FRAME + 128)?;
        Ok(())
    }
    pub fn receive(&mut self) -> Result<Vec<u8>, SecureTransportError> {
        let ciphertext = read_frame(&mut self.stream, MAX_TRANSPORT_FRAME + 128)?;
        let mut plaintext = vec![0u8; ciphertext.len()];
        let n = self.transport.read_message(&ciphertext, &mut plaintext)?;
        plaintext.truncate(n);
        Ok(plaintext)
    }
}

/// Initiates a mutually authenticated Noise XX session. `trusted_node_ids` is
/// a TOFU/allow-list boundary; unknown peers are rejected.
pub fn connect(
    address: SocketAddr,
    identity: &NoiseIdentity,
    trusted_node_ids: &[[u8; 32]],
    timeout: Duration,
) -> Result<SecurePeer, SecureTransportError> {
    let mut stream = TcpStream::connect_timeout(&address, timeout)?;
    stream.set_nodelay(true)?;
    stream.set_read_timeout(Some(timeout))?;
    stream.set_write_timeout(Some(timeout))?;
    let mut state = identity.builder()?;
    let mut buf = vec![0u8; MAX_HANDSHAKE_FRAME];
    let n = state.write_message(&[], &mut buf)?;
    write_frame(&mut stream, &buf[..n], MAX_HANDSHAKE_FRAME)?;
    let msg2 = read_frame(&mut stream, MAX_HANDSHAKE_FRAME)?;
    state.read_message(&msg2, &mut buf)?;
    let n = state.write_message(&[], &mut buf)?;
    write_frame(&mut stream, &buf[..n], MAX_HANDSHAKE_FRAME)?;
    let remote_static: [u8; 32] = state
        .get_remote_static()
        .ok_or(SecureTransportError::InvalidFrame)?
        .try_into()
        .map_err(|_| SecureTransportError::InvalidFrame)?;
    let remote_node_id = node_id(&remote_static);
    if !trusted_node_ids.iter().any(|id| id == &remote_node_id) {
        return Err(SecureTransportError::UntrustedPeer);
    }
    let transport = state.into_transport_mode()?;
    Ok(SecurePeer { stream, transport, remote_static, remote_node_id })
}

/// Accepts one inbound Noise XX session, applying the same explicit trust policy.
pub fn accept(
    mut stream: TcpStream,
    identity: &NoiseIdentity,
    trusted_node_ids: &[[u8; 32]],
    timeout: Duration,
) -> Result<SecurePeer, SecureTransportError> {
    stream.set_nodelay(true)?;
    stream.set_read_timeout(Some(timeout))?;
    stream.set_write_timeout(Some(timeout))?;
    let mut state = identity.responder_builder()?;
    let mut buf = vec![0u8; MAX_HANDSHAKE_FRAME];
    let msg1 = read_frame(&mut stream, MAX_HANDSHAKE_FRAME)?;
    state.read_message(&msg1, &mut buf)?;
    let n = state.write_message(&[], &mut buf)?;
    write_frame(&mut stream, &buf[..n], MAX_HANDSHAKE_FRAME)?;
    let msg3 = read_frame(&mut stream, MAX_HANDSHAKE_FRAME)?;
    state.read_message(&msg3, &mut buf)?;
    let remote_static: [u8; 32] = state
        .get_remote_static()
        .ok_or(SecureTransportError::InvalidFrame)?
        .try_into()
        .map_err(|_| SecureTransportError::InvalidFrame)?;
    let remote_node_id = node_id(&remote_static);
    if !trusted_node_ids.iter().any(|id| id == &remote_node_id) {
        return Err(SecureTransportError::UntrustedPeer);
    }
    let transport = state.into_transport_mode()?;
    Ok(SecurePeer { stream, transport, remote_static, remote_node_id })
}

fn node_id(static_key: &[u8]) -> [u8; 32] {
    let mut bytes = Vec::with_capacity(NODE_DOMAIN.len() + static_key.len());
    bytes.extend_from_slice(NODE_DOMAIN);
    bytes.extend_from_slice(static_key);
    rept_crypto::sha256(&bytes)
}
fn write_frame<W: Write>(w: &mut W, bytes: &[u8], max: usize) -> Result<(), SecureTransportError> {
    if bytes.is_empty() || bytes.len() > max || bytes.len() > u32::MAX as usize {
        return Err(SecureTransportError::InvalidFrame);
    }
    w.write_all(&(bytes.len() as u32).to_be_bytes())?;
    w.write_all(bytes)?;
    Ok(())
}
fn read_frame<R: Read>(r: &mut R, max: usize) -> Result<Vec<u8>, SecureTransportError> {
    let mut len = [0u8; 4]; r.read_exact(&mut len)?;
    let n = u32::from_be_bytes(len) as usize;
    if n == 0 || n > max { return Err(SecureTransportError::InvalidFrame); }
    let mut out = vec![0u8; n]; r.read_exact(&mut out)?; Ok(out)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn node_id_is_stable_and_key_specific() {
        let a = NoiseIdentity::from_private_key([1; 32]).unwrap();
        let a2 = NoiseIdentity::from_private_key([1; 32]).unwrap();
        let b = NoiseIdentity::from_private_key([2; 32]).unwrap();
        assert_eq!(a.node_id(), a2.node_id());
        assert_ne!(a.node_id(), b.node_id());
    }

    #[test]
    fn noise_handshake_encrypts_and_authenticates_both_sides() {
        use std::{net::TcpListener, thread};
        let a = NoiseIdentity::from_private_key([11; 32]).unwrap();
        let b = NoiseIdentity::from_private_key([22; 32]).unwrap();
        let listener = TcpListener::bind("127.0.0.1:0").unwrap();
        let address = listener.local_addr().unwrap();
        let b_id = b.node_id();
        let a_id = a.node_id();
        let server = thread::spawn(move || {
            let (stream, _) = listener.accept().unwrap();
            let mut peer = accept(stream, &b, &[a_id], Duration::from_secs(3)).unwrap();
            assert_eq!(peer.remote_node_id(), a_id);
            assert_eq!(peer.receive().unwrap(), b"hello secure peer");
            peer.send(b"ack").unwrap();
        });
        let mut client = connect(address, &a, &[b_id], Duration::from_secs(3)).unwrap();
        assert_eq!(client.remote_node_id(), b_id);
        client.send(b"hello secure peer").unwrap();
        assert_eq!(client.receive().unwrap(), b"ack");
        server.join().unwrap();
    }
}
