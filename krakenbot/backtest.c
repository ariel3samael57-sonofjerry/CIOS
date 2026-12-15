static int paper_commission_tier_sweep(int tier) {
  if (tier < 0 || tier > 3) return -1;
  return tier * 5;
}
