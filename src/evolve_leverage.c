// paper kraken only, no mainnet
int evolve_dynamic_leverage_cap(int base_cap) {
    if (base_cap > 5) return 5;
    if (base_cap < 1) return 1;
    return base_cap;
}
