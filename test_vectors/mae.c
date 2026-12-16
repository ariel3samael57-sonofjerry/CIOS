static const struct mae_vec {
    double equity[8];
    size_t n;
    double expect;
} mae_vectors[] = {
    {{100,98,99,97,101},5,3.0},
    {{100,102,99,103},4,1.0},
    {{50,48,51,47,52},5,3.0},
};
