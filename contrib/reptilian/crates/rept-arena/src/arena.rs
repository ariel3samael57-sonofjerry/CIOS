//! Bump allocator for `arena { ... }` blocks.
//!
//! Arena semantics: memory allocated inside an arena block is freed
//! when the block exits, as a single operation. Individual frees are
//! not permitted — the checker rejects `free(arena_alloc(...))`.

use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Mutex;

pub struct Arena {
    base:    Mutex<Vec<u8>>,
    cursor:  AtomicUsize,
    peak:    AtomicUsize,
}

impl Arena {
    pub fn new() -> Self {
        Self {
            base:   Mutex::new(Vec::new()),
            cursor: AtomicUsize::new(0),
            peak:   AtomicUsize::new(0),
        }
    }

    /// Reserve the arena's capacity up front. In native code, this is
    /// a single `malloc(capacity)`; in the interpreter it's a Vec.
    pub fn reserve(&self, capacity: usize) {
        let mut base = self.base.lock().unwrap();
        if base.len() < capacity {
            base.resize(capacity, 0);
        }
    }

    pub fn alloc(&self, n: usize) -> Option<u64> {
        let base = self.base.lock().unwrap();
        let cap = base.len();
        drop(base);
        let old = self.cursor.fetch_add(n, Ordering::SeqCst);
        let end = old + n;
        if end > cap { return None; }
        let p = self.peak.fetch_max(end, Ordering::SeqCst);
        let _ = p;
        Some(old as u64)
    }

    pub fn reset(&self) {
        self.cursor.store(0, Ordering::SeqCst);
    }

    pub fn used(&self) -> usize { self.cursor.load(Ordering::SeqCst) }
    pub fn peak(&self) -> usize { self.peak.load(Ordering::SeqCst) }
    pub fn capacity(&self) -> usize { self.base.lock().unwrap().len() }
}

impl Default for Arena { fn default() -> Self { Self::new() } }