int paper_partial_fill(int total, int filled, int next) {
    if (filled >= total) return total;
    int remain = total - filled;
    if (next > remain) next = remain;
    return filled + next;
}
