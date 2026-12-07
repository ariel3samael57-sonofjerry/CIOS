/* fp edge vectors for Skynet numerics */
static const struct { double v; const char *name; } fp_edges[] = {
    { 0.0, "zero" },
    { -0.0, "negzero" },
    { 1.0/0.0, "inf" },
    { -1.0/0.0, "neginf" },
    { 0.0/0.0, "nan" },
    { 1e-320, "subnorm" },
};
