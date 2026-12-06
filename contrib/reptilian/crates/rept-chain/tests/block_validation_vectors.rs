//! Job #793: test vectors for local-chain block validation (rept-chain).
//!
//! Offline only: fixed test keys, no network, no wallets. Each vector builds a
//! well-formed block, applies one defect, and checks that
//! `Block::validate_structure` reports exactly the expected `ChainError`.
//! Golden hashes were computed independently (Python hashlib over the
//! documented canonical byte layout), so they pin the wire format.

use rept_chain::*;
use rept_crypto::{ed25519_public_key, ed25519_sign};

const CHAIN: ChainId = ChainId(77);
const PARENT: [u8; 32] = [3; 32];

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|b| format!("{b:02x}")).collect()
}

fn signed_tx(secret: [u8; 32], nonce: u64, value: u128) -> Transaction {
    let public = ed25519_public_key(&secret).unwrap();
    let from = Address::from_public_key(&public);
    let mut tx = Transaction::unsigned(
        CHAIN,
        nonce,
        from,
        Some(Address([9; 20])),
        value,
        50_000,
        2,
        b"call".to_vec(),
        SignatureScheme::Ed25519,
    );
    tx.public_key = public.to_vec();
    tx.signature = ed25519_sign(&secret, &tx.signing_bytes().unwrap())
        .unwrap()
        .to_vec();
    tx
}

fn receipt_for(tx: &Transaction, cumulative: u64) -> TransactionReceipt {
    TransactionReceipt {
        transaction_id: tx.id().unwrap(),
        success: true,
        gas_used: 21_000,
        cumulative_gas_used: cumulative,
        logs: vec![],
    }
}

/// Recompute both roots so only the intended defect remains.
fn seal(mut block: Block) -> Block {
    block.header.transaction_root = block.transaction_root().unwrap();
    block.header.receipt_root = block.receipt_root().unwrap();
    block
}

fn good_block() -> Block {
    let txs = vec![signed_tx([7; 32], 0, 42), signed_tx([8; 32], 0, 5)];
    let receipts = vec![receipt_for(&txs[0], 21_000), receipt_for(&txs[1], 42_000)];
    seal(Block {
        header: BlockHeader {
            protocol_version: PROTOCOL_VERSION,
            chain_id: CHAIN,
            height: 1,
            parent_hash: PARENT,
            transaction_root: [0; 32],
            receipt_root: [0; 32],
            state_root: [0; 32],
            timestamp: 1_800_000_000,
            proposer: Address([4; 20]),
            extra_data: vec![],
        },
        transactions: txs,
        receipts,
    })
}

fn check(block: &Block, want: Result<(), ChainError>) {
    assert_eq!(block.validate_structure(CHAIN, PARENT), want);
}

#[test]
fn v01_valid_two_tx_block() {
    check(&good_block(), Ok(()));
}

#[test]
fn v02_unsupported_version() {
    let mut b = good_block();
    b.header.protocol_version = 2;
    check(&b, Err(ChainError::UnsupportedVersion));
}

#[test]
fn v03_wrong_chain() {
    let mut b = good_block();
    b.header.chain_id = ChainId(78);
    check(&b, Err(ChainError::WrongChain));
}

#[test]
fn v04_parent_mismatch() {
    assert_eq!(
        good_block().validate_structure(CHAIN, [8; 32]),
        Err(ChainError::ParentMismatch)
    );
}

#[test]
fn v05_receipt_count_mismatch() {
    let mut b = good_block();
    b.receipts.pop();
    check(&b, Err(ChainError::ReceiptCountMismatch));
}

#[test]
fn v06_stale_transaction_root_after_tamper() {
    let mut b = good_block();
    b.transactions[1].value += 1; // header roots not recomputed
    check(&b, Err(ChainError::InvalidTransactionRoot));
}

#[test]
fn v07_stale_receipt_root() {
    let mut b = good_block();
    b.receipts[0].gas_used += 1;
    check(&b, Err(ChainError::InvalidReceiptRoot));
}

#[test]
fn v08_tampered_tx_with_resealed_roots_fails_signature() {
    let mut b = good_block();
    b.transactions[0].value += 1;
    let b = seal(b);
    check(&b, Err(ChainError::InvalidSignature));
}

#[test]
fn v09_sender_mismatch() {
    let mut b = good_block();
    b.transactions[0].from = Address([1; 20]);
    let b = seal(b);
    check(&b, Err(ChainError::SenderMismatch));
}

#[test]
fn v10_bad_signature_length() {
    let mut b = good_block();
    b.transactions[1].signature.truncate(63);
    let b = seal(b);
    check(&b, Err(ChainError::InvalidKeyOrSignatureLength));
}

#[test]
fn v11_receipt_for_other_transaction() {
    let mut b = good_block();
    b.receipts.swap(0, 1);
    let b = seal(b);
    check(&b, Err(ChainError::MalformedEncoding));
}

#[test]
fn v12_cross_chain_transaction_in_block() {
    let mut b = good_block();
    let secret = [7u8; 32];
    let public = ed25519_public_key(&secret).unwrap();
    let mut tx = Transaction::unsigned(
        ChainId(78),
        0,
        Address::from_public_key(&public),
        None,
        1,
        21_000,
        1,
        vec![],
        SignatureScheme::Ed25519,
    );
    tx.public_key = public.to_vec();
    tx.signature = ed25519_sign(&secret, &tx.signing_bytes().unwrap())
        .unwrap()
        .to_vec();
    b.receipts[0] = receipt_for(&tx, 21_000);
    b.transactions[0] = tx;
    let b = seal(b);
    check(&b, Err(ChainError::WrongChain));
}

#[test]
fn v13_too_many_transactions_checked_before_roots() {
    let mut b = good_block();
    let tx = b.transactions[0].clone();
    b.transactions = vec![tx; MAX_TRANSACTIONS_PER_BLOCK + 1];
    check(&b, Err(ChainError::TooManyTransactions));
}

#[test]
fn v14_check_order_version_before_chain_before_parent() {
    let mut b = good_block();
    b.header.protocol_version = 9;
    b.header.chain_id = ChainId(1);
    assert_eq!(
        b.validate_structure(CHAIN, [0; 32]),
        Err(ChainError::UnsupportedVersion)
    );
    b.header.protocol_version = PROTOCOL_VERSION;
    assert_eq!(
        b.validate_structure(CHAIN, [0; 32]),
        Err(ChainError::WrongChain)
    );
}

#[test]
fn v15_empty_block_golden_roots_and_header_hash() {
    let b = seal(Block {
        header: BlockHeader {
            protocol_version: PROTOCOL_VERSION,
            chain_id: CHAIN,
            height: 0,
            parent_hash: [0; 32],
            transaction_root: [0; 32],
            receipt_root: [0; 32],
            state_root: [0; 32],
            timestamp: 1_800_000_000,
            proposer: Address([4; 20]),
            extra_data: b"genesis".to_vec(),
        },
        transactions: vec![],
        receipts: vec![],
    });
    assert_eq!(
        hex(&b.header.transaction_root),
        "8a50b10191a3a15fc2a6db5cbe2f50cc187f2145ee2202fc37263fe99d99bc39"
    );
    assert_eq!(
        hex(&b.header.receipt_root),
        "67dcc7023e0649a23fbc297319e7e407a23421b0dde09c6c5a1b762aea6a0a74"
    );
    assert_eq!(
        hex(&b.hash().unwrap()),
        "7630d691978254d2a56dc7ab20f4c38821b9ec20a6baacfa66f5579f29cd825c"
    );
    assert_eq!(b.validate_structure(CHAIN, [0; 32]), Ok(()));
}

#[test]
fn v16_header_hash_commits_to_every_field() {
    let base = good_block().header;
    let h0 = base.hash().unwrap();
    let mut variants = Vec::new();
    let mut h = base.clone();
    h.height += 1;
    variants.push(h);
    let mut h = base.clone();
    h.timestamp += 1;
    variants.push(h);
    let mut h = base.clone();
    h.state_root[0] ^= 1;
    variants.push(h);
    let mut h = base.clone();
    h.proposer.0[19] ^= 1;
    variants.push(h);
    let mut h = base.clone();
    h.extra_data.push(0);
    variants.push(h);
    for v in variants {
        assert_ne!(v.hash().unwrap(), h0);
    }
    let mut big = base;
    big.extra_data = vec![0; 1025];
    assert_eq!(big.hash(), Err(ChainError::PayloadTooLarge));
}
