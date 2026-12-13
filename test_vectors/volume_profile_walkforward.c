int walk_forward_volume_profile_nodes(void) {
    /* paper backtest only */
    double nodes[4] = {0};
    for (int i = 0; i < 4; i++) nodes[i] = i * 0.25;
    return (nodes[3] > 0.0) ? 1 : 0;
}
