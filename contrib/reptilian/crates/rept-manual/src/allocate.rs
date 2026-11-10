use std::collections::HashMap;
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::Mutex;

static NEXT_PTR: AtomicU64 = AtomicU64::new(0x1000_0000);

#[derive(Debug)]
pub struct ManualHeap {
    live: Mutex<HashMap<u64, usize>>, // ptr -> byte size
}

impl ManualHeap {
    pub fn new() -> Self {
        Self { live: Mutex::new(HashMap::new()) }
    }

    pub fn alloc(&self, size: usize) -> u64 {
        let ptr = NEXT_PTR.fetch_add(size as u64 + 16, Ordering::SeqCst);
        self.live.lock().unwrap().insert(ptr, size);
        ptr
    }

    pub fn free(&self, ptr: u64) -> Result<(), String> {
        let removed = self.live.lock().unwrap().remove(&ptr);
        match removed {
            Some(_) => Ok(()),
            None    => Err(format!("free of unknown pointer: 0x{:x}", ptr)),
        }
    }

    pub fn live_count(&self) -> usize {
        self.live.lock().unwrap().len()
    }
}

impl Default for ManualHeap {
    fn default() -> Self { Self::new() }
}