int mfi_overbought_paper(float mfi) {
    if (mfi > 80.0f) return 1;
    return 0;
}
