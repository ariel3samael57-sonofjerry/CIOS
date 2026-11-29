//! Local fork choice for the Reptilian node.
//!
//! The node is a local single-node chain: there is no peer consensus yet,
//! so "fork resolution" here means choosing between competing local
//! chains (e.g. two blocks built on the same parent by different local
//! runs, or a re-imported chain). Rules:
//!
//! - A header is only admitted if its parent is already known (or it is
//!   a height-1 block on the zero genesis parent) and its height is
//!   exactly parent height + 1, on the expected chain id.
//! - The canonical head is the highest known header; ties are broken by
//!   lowest block hash, so the choice is deterministic across nodes.
//! - When a new head belongs to a different branch, [`ForkOutcome::Reorg`]
//!   reports the blocks to unwind (old head back to the common ancestor)
//!   and the blocks to apply (ancestor's child forward to the new head).
//!
//! This module is pure: no I/O, no network, no signing. It only orders
//! headers the caller has already structurally validated. Wiring it into
//! the node (which currently validates a single linear chain on open) is
//! a follow-up; the node keeps its linear validation until then.

use std::collections::HashMap;

use rept_crypto::Hash32;

use crate::{BlockHeader, ChainError, ChainId, PROTOCOL_VERSION};

/// Outcome of admitting one header.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum ForkOutcome {
    /// The header extends the canonical chain; it is the new head.
    ExtendedCanonical { head: Hash32 },
    /// The header extends a side fork that does not beat the head.
    ExtendedSideFork { head: Hash32 },
    /// The header makes its branch canonical; unwind/apply describe the reorg.
    Reorg {
        head: Hash32,
        unwind: Vec<Hash32>,
        apply: Vec<Hash32>,
    },
    /// The header was already known; nothing changed.
    Duplicate { head: Hash32 },
}

/// Longest-chain fork choice over admitted headers.
pub struct ForkChoice {
    chain_id: ChainId,
    headers: HashMap<Hash32, BlockHeader>,
    head: Option<Hash32>,
}

impl ForkChoice {
    /// Empty fork choice for one chain id.
    pub fn new(chain_id: ChainId) -> Self {
        Self {
            chain_id,
            headers: HashMap::new(),
            head: None,
        }
    }

    /// Current canonical head, if any block has been admitted.
    pub fn head(&self) -> Option<Hash32> {
        self.head
    }

    /// Height of the canonical head (0 when empty).
    pub fn head_height(&self) -> u64 {
        self.head
            .and_then(|h| self.headers.get(&h))
            .map(|hdr| hdr.height)
            .unwrap_or(0)
    }

    /// True if this header (by hash) has already been admitted.
    pub fn contains(&self, hash: Hash32) -> bool {
        self.headers.contains_key(&hash)
    }

    /// The admitted header for a hash, if any.
    pub fn header(&self, hash: Hash32) -> Option<&BlockHeader> {
        self.headers.get(&hash)
    }

    /// Admit one header and report what it does to the canonical head.
    pub fn add_header(&mut self, header: BlockHeader) -> Result<ForkOutcome, ChainError> {
        if header.protocol_version != PROTOCOL_VERSION {
            return Err(ChainError::UnsupportedVersion);
        }
        if header.chain_id != self.chain_id {
            return Err(ChainError::WrongChain);
        }
        let hash = header.hash()?;
        if self.headers.contains_key(&hash) {
            return Ok(ForkOutcome::Duplicate {
                head: self.head.unwrap_or(hash),
            });
        }
        if header.parent_hash == [0; 32] {
            if header.height != 1 {
                return Err(ChainError::ParentMismatch);
            }
        } else {
            let parent = self
                .headers
                .get(&header.parent_hash)
                .ok_or(ChainError::ParentMismatch)?;
            if header.height != parent.height + 1 {
                return Err(ChainError::ParentMismatch);
            }
        }
        self.headers.insert(hash, header);
        let Some(old_head) = self.head else {
            self.head = Some(hash);
            return Ok(ForkOutcome::ExtendedCanonical { head: hash });
        };
        let old_height = self.headers[&old_head].height;
        let new_height = self.headers[&hash].height;
        if new_height > old_height {
            let (unwind, apply) = self.reorg_path(old_head, hash).unwrap_or_default();
            self.head = Some(hash);
            if unwind.is_empty() {
                // The new head descends from the old head: plain extension.
                return Ok(ForkOutcome::ExtendedCanonical { head: hash });
            }
            return Ok(ForkOutcome::Reorg {
                head: hash,
                unwind,
                apply,
            });
        }
        if new_height == old_height && hash < old_head {
            let (unwind, apply) = self.reorg_path(old_head, hash).unwrap_or_default();
            self.head = Some(hash);
            if unwind.is_empty() {
                return Ok(ForkOutcome::ExtendedCanonical { head: hash });
            }
            return Ok(ForkOutcome::Reorg {
                head: hash,
                unwind,
                apply,
            });
        }
        Ok(ForkOutcome::ExtendedSideFork { head: old_head })
    }

    /// Unwind/apply lists to move from head `from` to head `to`.
    ///
    /// `unwind` runs from `from` back to (excluding) the common ancestor;
    /// `apply` runs from the ancestor's child forward to `to`. Returns
    /// `None` when either head is unknown or the chains share no ancestor
    /// (different geneses).
    pub fn reorg_path(&self, from: Hash32, to: Hash32) -> Option<(Vec<Hash32>, Vec<Hash32>)> {
        let mut from_chain: Vec<Hash32> = Vec::new();
        let mut cur = Some(from);
        while let Some(h) = cur {
            from_chain.push(h);
            let hdr = self.headers.get(&h)?;
            if hdr.parent_hash == [0; 32] {
                break;
            }
            cur = Some(hdr.parent_hash);
        }
        let mut apply_rev: Vec<Hash32> = Vec::new();
        let mut cur = Some(to);
        let ancestor = loop {
            let h = cur?;
            if from_chain.contains(&h) {
                break h;
            }
            apply_rev.push(h);
            let hdr = self.headers.get(&h)?;
            if hdr.parent_hash == [0; 32] {
                return None;
            }
            cur = Some(hdr.parent_hash);
        };
        let mut unwind: Vec<Hash32> = Vec::new();
        for h in &from_chain {
            if *h == ancestor {
                break;
            }
            unwind.push(*h);
        }
        apply_rev.reverse();
        Some((unwind, apply_rev))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::Address;

    /// Deterministic header builder for vectors: `tag` varies proposer
    /// and extra data so each header hashes differently.
    fn hdr(chain: ChainId, height: u64, parent: Hash32, tag: u8) -> BlockHeader {
        BlockHeader {
            protocol_version: PROTOCOL_VERSION,
            chain_id: chain,
            height,
            parent_hash: parent,
            transaction_root: [0; 32],
            receipt_root: [0; 32],
            state_root: [0; 32],
            timestamp: 1_800_000_000 + height,
            proposer: Address([tag; 20]),
            extra_data: vec![tag],
        }
    }

    fn hash_of(h: &BlockHeader) -> Hash32 {
        h.hash().unwrap()
    }

    /// Header like `hdr` but with a tag scanned upward from `start_tag`
    /// until its hash is above `above` — so a fork block at the same
    /// height as the canonical head loses the tie-break deterministically.
    fn hdr_above(
        chain: ChainId,
        height: u64,
        parent: Hash32,
        start_tag: u8,
        above: Hash32,
    ) -> BlockHeader {
        let mut tag = start_tag;
        loop {
            let h = hdr(chain, height, parent, tag);
            if hash_of(&h) > above {
                return h;
            }
            tag = tag.wrapping_add(1);
        }
    }

    /// Vector 1: linear extension — each block extends the canonical head.
    #[test]
    fn vector_linear_extension() {
        let chain = ChainId(77);
        let mut fc = ForkChoice::new(chain);
        let b1 = hdr(chain, 1, [0; 32], 1);
        let h1 = hash_of(&b1);
        assert_eq!(
            fc.add_header(b1),
            Ok(ForkOutcome::ExtendedCanonical { head: h1 })
        );
        let b2 = hdr(chain, 2, h1, 2);
        let h2 = hash_of(&b2);
        assert_eq!(
            fc.add_header(b2),
            Ok(ForkOutcome::ExtendedCanonical { head: h2 })
        );
        assert_eq!(fc.head(), Some(h2));
        assert_eq!(fc.head_height(), 2);
    }

    /// Vector 2: equal-height competing fork — lowest hash wins the tie.
    #[test]
    fn vector_equal_height_tiebreak() {
        let chain = ChainId(77);
        let mut fc = ForkChoice::new(chain);
        let b1 = hdr(chain, 1, [0; 32], 1);
        let h1 = hash_of(&b1);
        fc.add_header(b1).unwrap();
        let x = hdr(chain, 2, h1, 10);
        let y = hdr(chain, 2, h1, 20);
        let hx = hash_of(&x);
        let hy = hash_of(&y);
        let (winner, loser) = if hx < hy { (x, y) } else { (y, x) };
        let hw = hash_of(&winner);
        let hl = hash_of(&loser);
        assert_eq!(
            fc.add_header(winner),
            Ok(ForkOutcome::ExtendedCanonical { head: hw })
        );
        assert_eq!(
            fc.add_header(loser),
            Ok(ForkOutcome::ExtendedSideFork { head: hw })
        );
        assert_eq!(fc.head(), Some(hw));
        assert!(fc.contains(hl));
    }

    /// Vector 3: a longer fork overtakes — reorg unwinds/applies exactly.
    #[test]
    fn vector_longer_fork_reorgs() {
        let chain = ChainId(77);
        let mut fc = ForkChoice::new(chain);
        let a1 = hdr(chain, 1, [0; 32], 1);
        let ha1 = hash_of(&a1);
        fc.add_header(a1).unwrap();
        let a2 = hdr(chain, 2, ha1, 2);
        let ha2 = hash_of(&a2);
        fc.add_header(a2).unwrap();
        let a3 = hdr(chain, 3, ha2, 3);
        let ha3 = hash_of(&a3);
        fc.add_header(a3).unwrap();
        // Side fork from a1: b2, b3, then b4 overtakes a3.
        let b2 = hdr(chain, 2, ha1, 12);
        let hb2 = hash_of(&b2);
        assert_eq!(
            fc.add_header(b2),
            Ok(ForkOutcome::ExtendedSideFork { head: ha3 })
        );
        // b3 must lose the height-3 tie-break against a3, so scan its tag.
        let b3 = hdr_above(chain, 3, hb2, 13, ha3);
        let hb3 = hash_of(&b3);
        assert_eq!(
            fc.add_header(b3),
            Ok(ForkOutcome::ExtendedSideFork { head: ha3 })
        );
        let b4 = hdr(chain, 4, hb3, 14);
        let hb4 = hash_of(&b4);
        assert_eq!(
            fc.add_header(b4),
            Ok(ForkOutcome::Reorg {
                head: hb4,
                unwind: vec![ha3, ha2],
                apply: vec![hb2, hb3, hb4],
            })
        );
        assert_eq!(fc.head(), Some(hb4));
        assert_eq!(fc.head_height(), 4);
    }

    /// Vector 4: a shorter fork is ignored — head does not move.
    #[test]
    fn vector_shorter_fork_ignored() {
        let chain = ChainId(77);
        let mut fc = ForkChoice::new(chain);
        let a1 = hdr(chain, 1, [0; 32], 1);
        let ha1 = hash_of(&a1);
        fc.add_header(a1).unwrap();
        let a2 = hdr(chain, 2, ha1, 2);
        let ha2 = hash_of(&a2);
        fc.add_header(a2).unwrap();
        let a3 = hdr(chain, 3, ha2, 3);
        let ha3 = hash_of(&a3);
        fc.add_header(a3).unwrap();
        let b2 = hdr(chain, 2, ha1, 12);
        let hb2 = hash_of(&b2);
        assert_eq!(
            fc.add_header(b2),
            Ok(ForkOutcome::ExtendedSideFork { head: ha3 })
        );
        assert_eq!(fc.head(), Some(ha3));
        assert_eq!(fc.head_height(), 3);
        assert!(fc.contains(hb2));
    }

    /// Vector 5: deep reorg — fork from height 1 grows past height 5.
    #[test]
    fn vector_deep_reorg() {
        let chain = ChainId(77);
        let mut fc = ForkChoice::new(chain);
        let mut parent = [0; 32];
        let mut canonical = Vec::new();
        for (i, tag) in (1..=5u64).zip([1u8, 2, 3, 4, 5]) {
            let b = hdr(chain, i, parent, tag);
            parent = hash_of(&b);
            canonical.push(parent);
            fc.add_header(b).unwrap();
        }
        // Fork from block 1 (canonical[0]) with 5 blocks (heights 2..6).
        // The height-5 fork block must lose the tie-break against a5.
        let mut fork = Vec::new();
        let mut fparent = canonical[0];
        for (i, tag) in (2..=6u64).zip([11u8, 12, 13, 14, 15]) {
            let b = if i == 5 {
                hdr_above(chain, i, fparent, tag, canonical[4])
            } else {
                hdr(chain, i, fparent, tag)
            };
            fparent = hash_of(&b);
            fork.push(fparent);
            if i < 6 {
                assert!(matches!(
                    fc.add_header(b),
                    Ok(ForkOutcome::ExtendedSideFork { .. })
                ));
            }
        }
        // The 6th block (height 6) overtakes: unwind a2..a5, apply f2..f6.
        let b6 = hdr(chain, 6, fork[3], 15);
        let hb6 = hash_of(&b6);
        assert_eq!(fork[4], hb6);
        assert_eq!(
            fc.add_header(b6),
            Ok(ForkOutcome::Reorg {
                head: hb6,
                unwind: vec![canonical[4], canonical[3], canonical[2], canonical[1]],
                apply: fork.clone(),
            })
        );
        assert_eq!(fc.head_height(), 6);
    }

    /// Vector 6: unknown parent is rejected.
    #[test]
    fn vector_unknown_parent_rejected() {
        let chain = ChainId(77);
        let mut fc = ForkChoice::new(chain);
        let orphan = hdr(chain, 5, [9; 32], 1);
        assert_eq!(
            fc.add_header(orphan),
            Err(ChainError::ParentMismatch)
        );
    }

    /// Vector 7: known parent but wrong height is rejected.
    #[test]
    fn vector_wrong_height_rejected() {
        let chain = ChainId(77);
        let mut fc = ForkChoice::new(chain);
        let b1 = hdr(chain, 1, [0; 32], 1);
        let h1 = hash_of(&b1);
        fc.add_header(b1).unwrap();
        let bad = hdr(chain, 3, h1, 2);
        assert_eq!(fc.add_header(bad), Err(ChainError::ParentMismatch));
    }

    /// Vector 8: wrong chain id is rejected.
    #[test]
    fn vector_wrong_chain_rejected() {
        let mut fc = ForkChoice::new(ChainId(77));
        let other = hdr(ChainId(78), 1, [0; 32], 1);
        assert_eq!(fc.add_header(other), Err(ChainError::WrongChain));
    }

    /// Vector 9: admitting the same header twice is idempotent.
    #[test]
    fn vector_duplicate_is_idempotent() {
        let chain = ChainId(77);
        let mut fc = ForkChoice::new(chain);
        let b1 = hdr(chain, 1, [0; 32], 1);
        let h1 = hash_of(&b1);
        assert_eq!(
            fc.add_header(b1.clone()),
            Ok(ForkOutcome::ExtendedCanonical { head: h1 })
        );
        assert_eq!(
            fc.add_header(b1),
            Ok(ForkOutcome::Duplicate { head: h1 })
        );
        assert_eq!(fc.head_height(), 1);
    }

    /// Vector 10: a fork that loses the tie-break, then extends to win.
    #[test]
    fn vector_tiebreak_flip_then_overtake() {
        let chain = ChainId(77);
        let mut fc = ForkChoice::new(chain);
        let b1 = hdr(chain, 1, [0; 32], 1);
        let h1 = hash_of(&b1);
        fc.add_header(b1).unwrap();
        let x = hdr(chain, 2, h1, 10);
        let y = hdr(chain, 2, h1, 20);
        let hx = hash_of(&x);
        let hy = hash_of(&y);
        let (winner, loser) = if hx < hy { (x, y) } else { (y, x) };
        let hw = hash_of(&winner);
        let hl = hash_of(&loser);
        fc.add_header(winner).unwrap();
        assert_eq!(
            fc.add_header(loser),
            Ok(ForkOutcome::ExtendedSideFork { head: hw })
        );
        // Extend the losing fork: it overtakes at height 3.
        let z = hdr(chain, 3, hl, 30);
        let hz = hash_of(&z);
        assert_eq!(
            fc.add_header(z),
            Ok(ForkOutcome::Reorg {
                head: hz,
                unwind: vec![hw],
                apply: vec![hl, hz],
            })
        );
        assert_eq!(fc.head(), Some(hz));
    }

    /// Vector 11: reorg_path reports unwind/apply against a shared ancestor.
    #[test]
    fn vector_reorg_path_common_ancestor() {
        let chain = ChainId(77);
        let mut fc = ForkChoice::new(chain);
        let a1 = hdr(chain, 1, [0; 32], 1);
        let ha1 = hash_of(&a1);
        fc.add_header(a1).unwrap();
        let a2 = hdr(chain, 2, ha1, 2);
        let ha2 = hash_of(&a2);
        fc.add_header(a2).unwrap();
        let a3 = hdr(chain, 3, ha2, 3);
        let ha3 = hash_of(&a3);
        fc.add_header(a3).unwrap();
        let b2 = hdr(chain, 2, ha1, 12);
        let hb2 = hash_of(&b2);
        fc.add_header(b2).unwrap();
        let b3 = hdr(chain, 3, hb2, 13);
        let hb3 = hash_of(&b3);
        fc.add_header(b3).unwrap();
        assert_eq!(
            fc.reorg_path(ha3, hb3),
            Some((vec![ha3, ha2], vec![hb2, hb3]))
        );
        assert_eq!(fc.reorg_path(ha3, ha3), Some((vec![], vec![])));
        assert_eq!(fc.reorg_path([7; 32], hb3), None);
    }

    /// Vector 12: only a height-1 block may sit on the zero parent.
    #[test]
    fn vector_genesis_parent_rules() {
        let chain = ChainId(77);
        let mut fc = ForkChoice::new(chain);
        let bad = hdr(chain, 2, [0; 32], 1);
        assert_eq!(fc.add_header(bad), Err(ChainError::ParentMismatch));
        let good = hdr(chain, 1, [0; 32], 1);
        assert!(fc.add_header(good).is_ok());
    }
}
