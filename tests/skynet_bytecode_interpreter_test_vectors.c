static const struct test_vec {
    const uint8_t *code;
    size_t len;
    int expect;
} skynet_loop_vectors[] = {
    {(const uint8_t[]){0x00}, 1, 0},
    {(const uint8_t[]){0x01, 0xFF}, 2, 1},
    {(const uint8_t[]){0x10, 0x00, 0x01}, 3, 0},
};
