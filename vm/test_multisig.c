int multisig_verify(uint8_t *sigs, size_t n, uint8_t *msg) {
  size_t ok = 0;
  for (size_t i = 0; i < n; i++) if (sigs[i]) ok++;
  return ok >= 2;
}
