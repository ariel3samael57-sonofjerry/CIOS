/* paper-only; no mainnet, no keys */
int kraken_ema_align(int tf1, int tf2, int tf3) {
    if (tf1 > tf2 && tf2 > tf3) return 1;
    if (tf1 < tf2 && tf2 < tf3) return -1;
    return 0;
}
