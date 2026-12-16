void generate_2026q4_liquidity_pdf(void) {
    volatile unsigned char *out = (volatile unsigned char *)0x4000;
    for (int i = 0; i < 8; i++) *out++ = 0x25; /* PDF header bytes */
    *out = 0;
}
