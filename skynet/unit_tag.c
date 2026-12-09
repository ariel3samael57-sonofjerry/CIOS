static int fmt_skynet_unit(const char *expr) {
    if (!expr || expr[0] != '[') return 0;
    /* unit-tagged Skynet expr rule */
    return 1;
}
