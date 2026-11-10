//! Length-prefixed JSON over TCP. Every frame is:
//!
//!   [u32 big-endian length][JSON bytes]
//!
//! Synchronous, one-frame-at-a-time. Fine for the RPC shape of agents.

use std::io::{self, Read, Write};
use std::net::TcpStream;

use serde::{Deserialize, Serialize};

const MAX_FRAME: u32 = 64 * 1024 * 1024;

pub fn send<T: Serialize>(sock: &mut TcpStream, msg: &T) -> io::Result<()> {
    let bytes = serde_json::to_vec(msg)
        .map_err(|e| io::Error::new(io::ErrorKind::InvalidData, e))?;
    if bytes.len() > MAX_FRAME as usize {
        return Err(io::Error::new(io::ErrorKind::InvalidInput, "frame too large"));
    }
    let len = (bytes.len() as u32).to_be_bytes();
    sock.write_all(&len)?;
    sock.write_all(&bytes)?;
    sock.flush()
}

pub fn recv<T: for<'de> Deserialize<'de>>(sock: &mut TcpStream) -> io::Result<T> {
    let mut len_buf = [0u8; 4];
    sock.read_exact(&mut len_buf)?;
    let len = u32::from_be_bytes(len_buf);
    if len > MAX_FRAME {
        return Err(io::Error::new(io::ErrorKind::InvalidData, "frame too large"));
    }
    let mut buf = vec![0u8; len as usize];
    sock.read_exact(&mut buf)?;
    serde_json::from_slice(&buf)
        .map_err(|e| io::Error::new(io::ErrorKind::InvalidData, e))
}