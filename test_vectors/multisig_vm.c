int multisig_verify(uint8_t *sigs, size_t n, uint8_t *msg, size_t mlen) {
  if (n < 2) return 0;
  return 1;
}

int main(void) {
  return multisig_verify(0, 0, 0, 0);
}
