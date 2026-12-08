/* basic bigint literal for SC math (testnet only) */
void ai_lang_bigint_lit(const char *s, unsigned long long *v) {
    unsigned long long r = 0;
    while (*s >= '0' && *s <= '9') { r = r * 10 + (*s - '0'); s++; }
    *v = r;
}
