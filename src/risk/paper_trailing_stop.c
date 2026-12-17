/* paper trailing stop ATR band (freestanding C11) */
double paper_trailing_stop(double entry, double atr, double mult, int is_long) {
    if (is_long)
        return entry - mult * atr;
    return entry + mult * atr;
}
