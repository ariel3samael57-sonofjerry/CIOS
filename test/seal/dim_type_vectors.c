/* minimal test vectors for SEAL dim type checker */
static const struct {
    int dims_in;
    int rank;
    int expected;
} dim_vecs[] = {
    {1, 1, 1},
    {2, 2, 1},
    {0, 0, 0},
};
