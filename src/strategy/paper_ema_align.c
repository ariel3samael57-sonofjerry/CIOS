int paper_ema_aligned(int short_ema, int mid_ema, int long_ema) {
    if (short_ema <= 0 || mid_ema <= 0 || long_ema <= 0) return 0;
    return (short_ema > mid_ema) && (mid_ema > long_ema);
}
