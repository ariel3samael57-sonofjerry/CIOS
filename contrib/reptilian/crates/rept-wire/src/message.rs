//! The message envelope exchanged between client and supervisor.

use serde::{Deserialize, Serialize};
use serde_json::Value as Json;

/// What the client sends to the supervisor.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "kind")]
pub enum ClientMessage {
    /// Upload the client's source so the server knows agent declarations.
    Load { source: String },
    /// Spawn an agent on the server. Returns a `Spawned` reply.
    Spawn { agent: String, as_id: u64 },
    /// Send a message to a previously-spawned agent.
    Invoke { agent_id: u64, msg: String, args: Vec<Json>, reply: bool },
    /// Shut down the connection.
    Bye,
}

/// What the supervisor sends back.
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "kind")]
pub enum ServerMessage {
    Loaded,
    Spawned { agent_id: u64 },
    Reply  { agent_id: u64, value: Json },
    Error  { message: String },
}