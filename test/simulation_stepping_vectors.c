static const struct {
    double dt;
    double pos_in;
    double vel_in;
    double pos_out;
    double vel_out;
} step_vectors[] = {
    {0.01, 0.0, 1.0, 0.01, 1.0},
    {0.0, 5.0, -2.0, 5.0, -2.0},
};
