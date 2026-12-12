/* local VM test vector for AI lang vesting */
int ai_lang_vest(uint64_t t, uint64_t start, uint64_t cliff, uint64_t end) {
  if (t < start) return 0;
  if (t < cliff) return 0;
  if (t >= end) return 10000;
  return (int)((t - start) * 10000 / (end - start));
}
