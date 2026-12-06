/* test vectors: Skynet sim scheduler under t3.micro load */
static const struct {
    unsigned timestep;
    unsigned jobs;
    unsigned expected;
} skynet_sched_vec[] = {
    {0, 198, 4},
    {1, 90, 3},
    {2, 57, 0},
};
