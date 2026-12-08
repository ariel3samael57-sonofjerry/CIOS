int skynet_verify(uint8_t *bc, size_t len) {
    if (!bc || len < 4) return 0;
    if (bc[0] != 0x53 || bc[1] != 0x4b) return 0;
    return 1;
}
