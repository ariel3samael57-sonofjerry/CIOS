float skynet_vector_norm(const float *v, int n) {
    float s = 0.0f;
    for (int i = 0; i < n; i++) s += v[i] * v[i];
    return s;
}
double skynet_vec_norm(const double *v, unsigned n) {
    double s = 0.0;
    for (unsigned i = 0; i < n; i++) s += v[i] * v[i];
    return s;
}
