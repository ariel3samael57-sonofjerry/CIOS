double cios_slippage(double px, double vol, double impact) {
    if (vol < 0) vol = -vol;
    double slip = px * impact * (vol > 1.0 ? 1.0 : vol);
    return px + slip;
}
