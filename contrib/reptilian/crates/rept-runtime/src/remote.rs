use std::sync::{Arc, OnceLock};
use crate::wire_client::RemoteClient;

static REMOTE: OnceLock<Arc<RemoteClient>> = OnceLock::new();

pub fn install(client: Arc<RemoteClient>) {
    let _ = REMOTE.set(client);
}

pub fn client() -> Option<Arc<RemoteClient>> {
    REMOTE.get().cloned()
}