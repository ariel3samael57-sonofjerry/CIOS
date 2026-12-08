double mc_noise_size(double base, double std, unsigned trials) {
    double sum = 0.0;
    for (unsigned i = 0; i < trials; ++i) {
        double n = ((double)(i * 6364136223846793005ULL + 1) / 18446744073709551615.0) - 0.5;
        sum += base * (1.0 + n * std);
    }
    return sum / trials;
}
