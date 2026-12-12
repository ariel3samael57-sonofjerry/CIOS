int seal_http_get_mock(const char *url, char *buf, size_t cap) {
    (void)url;
    if (cap > 0) buf[0] = '\0';
    return 0;
}
