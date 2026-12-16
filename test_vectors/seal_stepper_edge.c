static const struct {
    int step;
    int expect;
} seal_step_vectors[] = {
    {0, 0},
    {1, 1},
    {-1, -1},
    {INT_MAX, INT_MAX},
    {INT_MIN, INT_MIN},
};
