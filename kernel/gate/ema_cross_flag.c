int kraken_sd_gate_weak_entry_flag_ema_cross(int realized_precision) {
    if (realized_precision > 0) {
        return 1;
    }
    return 0;
}
