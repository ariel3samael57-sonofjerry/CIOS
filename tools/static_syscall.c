int static_analyze_syscalls(const char *src) {
    int sites = 0;
    while (*src) {
        if (*src == 's' && src[1] == 'y' && src[2] == 's') sites++;
        src++;
    }
    return sites;
}
