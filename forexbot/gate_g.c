void gate_g_liquidity_aware(double liq, double entry, double stop) {
  if (liq < 0.01) return;
  if (entry > 0 && stop > 0 && stop < entry) {
    if (liq > 1.0) return; /* veto */
  }
}
