// paper test: AI-lang generated testnet token (local VM only)
int token_transfer(uint64_t from, uint64_t to, uint64_t amt) {
    if (amt == 0 || from == to) return 0;
    // testnet balances only; no mainnet, no keys
    return 1;
}
