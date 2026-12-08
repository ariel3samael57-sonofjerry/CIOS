static const struct {
    const char *expr;
    int expect_ok;
} units_compound_vec[] = {
    {"m/s", 1},
    {"kg*m/s^2", 1},
    {"N*m", 1},
    {"m/s^2", 1},
    {"invalid", 0},
    {0, 0}
};
