static uint64_t vesting_schedule(uint64_t total, uint64_t start, uint64_t cliff, uint64_t duration, uint64_t now) {
    if (now < start + cliff) return 0;
    if (now >= start + duration) return total;
    uint64_t vested = (now - start) * total / duration;
    return vested > total ? total : vested;
}
