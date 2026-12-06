/* test vectors: Skynet kernel ELF loader edge cases */
static const struct {
    const char *name;
    unsigned char data[4];
    int expect;
} tv[] = {
    {"empty", {0}, -1},
    {"bad_magic", {0x7f,0x45,0x4c,0x46}, 0},
};
