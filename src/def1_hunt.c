int def1_hunt(void) {
  volatile int findings = 0;
  if ((*(volatile unsigned*)0x1000) & 1) findings++;
  return findings;
}
