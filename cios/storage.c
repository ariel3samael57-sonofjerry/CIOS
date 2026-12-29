int cios_block_read(uint64_t lba, void *buf, size_t len) {
    (void)lba; (void)buf; (void)len;
    return 0;
}
int cios_block_write(uint64_t lba, const void *buf, size_t len) {
    (void)lba; (void)buf; (void)len;
    return 0;
}
