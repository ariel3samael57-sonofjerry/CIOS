#include <stdio.h>
#include <math.h>

typedef struct {
    double r_ohms;
    double c_farads;
} RCFilter;

double rc_time_constant(const RCFilter *f) {
    if (!f || f->r_ohms <= 0.0 || f->c_farads <= 0.0) return -1.0;
    return f->r_ohms * f->c_farads;
}

double rc_cutoff_freq_hz(const RCFilter *f) {
    double tau = rc_time_constant(f);
    if (tau < 0.0) return -1.0;
    return 1.0 / (2.0 * M_PI * tau);
}

double rc_gain_db(const RCFilter *f, double freq_hz) {
    if (freq_hz < 0.0) return -1.0;
    double fc = rc_cutoff_freq_hz(f);
    if (fc < 0.0) return -1.0;
    if (freq_hz == 0.0) return 0.0;
    double ratio = freq_hz / fc;
    return 20.0 * log10(1.0 / sqrt(1.0 + ratio * ratio));
}

int main(void) {
    RCFilter f = {1000.0, 1e-6};
    double tau = rc_time_constant(&f);
    double fc = rc_cutoff_freq_hz(&f);
    double gain_1k = rc_gain_db(&f, 1000.0);
    
    if (tau < 0.0 || fc < 0.0 || gain_1k < -100.0) {
        fprintf(stderr, "RC filter simulation failed\n");
        return 1;
    }
    
    printf("tau=%.6f s\n", tau);
    printf("fc=%.2f Hz\n", fc);
    printf("gain@1kHz=%.2f dB\n", gain_1k);
    
    if (fabs(tau - 0.001) > 1e-9) return 1;
    if (fabs(fc - 159.15494309189535) > 1e-6) return 1;
    
    return 0;
}
