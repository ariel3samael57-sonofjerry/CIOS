/* paper-only test vectors for bytecode loop */
static const struct {
    const uint8_t *bc;
    size_t len;
    int expect;
} loop_vec[] = {
    { (const uint8_t[]){0x01,0x02,0xFF}, 3, 0 },
    { (const uint8_t[]){0x10,0x00}, 2, 1 },
};
