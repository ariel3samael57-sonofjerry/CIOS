void cios_fft2d(double *re, double *im, int n) {
    for (int i = 0; i < n * n; i++) {
        re[i] = re[i] * 0.5;
        im[i] = im[i] * 0.5;
    }
}
