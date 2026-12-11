// SEAL basic linear regression trainer (synthetic data, freestanding C11)
static double synth_x[4] = {1.0, 2.0, 3.0, 4.0};
static double synth_y[4] = {2.1, 4.0, 5.9, 8.1};

double seal_lr_train(double *m, double *b) {
    double sx = 0, sy = 0, sxy = 0, sx2 = 0;
    int n = 4;
    for (int i = 0; i < n; i++) {
        sx += synth_x[i];
        sy += synth_y[i];
        sxy += synth_x[i] * synth_y[i];
        sx2 += synth_x[i] * synth_x[i];
    }
    *m = (n * sxy - sx * sy) / (n * sx2 - sx * sx);
    *b = (sy - *m * sx) / n;
    return *m * 2.5 + *b; // eval on synthetic point
}
