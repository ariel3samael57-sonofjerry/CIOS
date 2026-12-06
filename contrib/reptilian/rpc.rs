//! Minimal read‑only JSON‑RPC client for Ethereum compatible nodes.
//! Provides `eth_blockNumber`, `eth_getBalance` and `eth_call`.
//! All calls are synchronous and use `ureq` for HTTP transport.
//! Errors are boxed to keep the API simple for the test harness.

use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use std::error::Error;

/// Simple JSON‑RPC request envelope.
#[derive(Serialize)]
struct JsonRpcRequest<'a> {
    jsonrpc: &'static str,
    method: &'a str,
    params: Value,
    id: u64,
}

/// JSON‑RPC response envelope with a generic result type.
#[derive(Deserialize)]
struct JsonRpcResponse<T> {
    jsonrpc: String,
    id: u64,
    result: T,
}

/// Read‑only client targeting an Ethereum JSON‑RPC endpoint.
pub struct JsonRpcClient {
    url: String,
    next_id: u64,
}

impl JsonRpcClient {
    /// Construct a new client for the given endpoint URL.
    pub fn new(url: impl Into<String>) -> Self {
        Self {
            url: url.into(),
            next_id: 1,
        }
    }

    fn next_id(&mut self) -> u64 {
        let id = self.next_id;
        self.next_id = self.next_id.wrapping_add(1);
        id
    }

    fn send<T: for<'de> Deserialize<'de>>(
        &mut self,
        method: &str,
        params: Value,
    ) -> Result<T, Box<dyn Error>> {
        let request = Json
