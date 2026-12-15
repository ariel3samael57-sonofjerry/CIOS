/* paper-only backtest: position sizing under leverage caps */
static unsigned long position_size(unsigned long equity, unsigned long cap, unsigned long risk_bps) {
    unsigned long lev = cap > 20 ? 20 : cap;
    unsigned long risk = equity * risk_bps / 10000;
    return risk * lev;
}
