// testnet-only vesting schedule skeleton (C11, freestanding)
// no mainnet, no keys, no live

typedef struct { unsigned long cliff; unsigned long duration; } Vesting;

unsigned long vesting_released(const Vesting *v, unsigned long now, unsigned long total) {
    if (now < v->cliff) return 0;
    if (now >= v->cliff + v->duration) return total;
    return total * (now - v->cliff) / v->duration;
}
