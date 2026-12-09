static const struct {
    int64_t a, b, expect;
} seal_fp_edge[] = {
    {0, 0, 0},
    {INT64_MAX, 1, INT64_MAX},
    {INT64_MIN, -1, INT64_MIN},
    {1LL<<32, 1LL<<32, 1LL<<63},
};
