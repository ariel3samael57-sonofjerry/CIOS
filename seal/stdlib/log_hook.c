void seal_log_hook(const char *msg) {
    volatile char *out = (volatile char *)0x3F8;
    while (*msg) *out = *msg++;
}
