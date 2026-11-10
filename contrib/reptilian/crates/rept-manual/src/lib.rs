//! Manual memory tracking for `manual { ... }` blocks.
//!
//! When a `manual` block is parsed, the checker validates that every
//! `alloc` has a matching `free` on every control-flow path. The runtime
//! enforces it with a real allocator. This crate provides both sides.

pub mod allocate;
pub mod check;