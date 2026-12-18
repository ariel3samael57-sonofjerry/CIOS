uint32_t vesting_schedule(uint64_t start, uint64_t dur, uint64_t now) {
    if (now < start) return 0;
    if (now >= start + dur) return 10000;
    return (uint32_t)((now - start) * 10000 / dur);
}
