#include <stdint.h>
#include <stddef.h>
#include <math.h>

static uint64_t mcg_state = 0x9e3779b97f4a7c15ULL;

static inline uint64_t mcg_next(void) {
    mcg_state ^= mcg_state >> 12;
    mcg_state ^= mcg_state << 25;
    mcg_state ^= mcg_state >> 27;
    return mcg_state * 0x2545F4914F6CDD1DULL;
}

static inline double mcg_uniform(void) {
    return (mcg_next() >> 11) * (1.0 / 9007199254740992.0);
}

void mc_seed(uint64_t seed) {
    mcg_state = seed ? seed : 0x9e3779b97f4a7c15ULL;
    for (int i = 0; i < 10; i++) mcg_next();
}

double mc_integrate(double (*f)(double), double a, double b, size_t n) {
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        double x = a + mcg_uniform() * (b - a);
        sum += f(x);
    }
    return sum * (b - a) / n;
}

double mc_integrate_2d(double (*f)(double, double),
                       double ax, double bx, double ay, double by,
                       size_t n) {
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        double x = ax + mcg_uniform() * (bx - ax);
        double y = ay + mcg_uniform() * (by - ay);
        sum += f(x, y);
    }
    return sum * (bx - ax) * (by - ay) / n;
}

double mc_expectation(double (*sample)(void), size_t n) {
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        sum += sample();
    }
    return sum / n;
}

double mc_variance(double (*sample)(void), size_t n) {
    double mean = 0.0, m2 = 0.0;
    for (size_t i = 0; i < n; i++) {
        double x = sample();
        double delta = x - mean;
        mean += delta / (i + 1);
        m2 += delta * (x - mean);
    }
    return n > 1 ? m2 / (n - 1) : 0.0;
}

double mc_quantile(double (*sample)(void), size_t n, double q) {
    static double buf[10000];
    size_t m = n < 10000 ? n : 10000;
    for (size_t i = 0; i < m; i++) buf[i] = sample();
    for (size_t i = 0; i < m - 1; i++) {
        for (size_t j = i + 1; j < m; j++) {
            if (buf[j] < buf[i]) {
                double tmp = buf[i];
                buf[i] = buf[j];
                buf[j] = tmp;
            }
        }
    }
    size_t idx = (size_t)(q * (m - 1));
    return buf[idx];
}

double mc_option_price(double s0, double k, double r, double sigma,
                       double t, int is_call, size_t n) {
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        double z = 0.0;
        double u1 = mcg_uniform();
        double u2 = mcg_uniform();
        if (u1 < 1e-10) u1 = 1e-10;
        z = sqrt(-2.0 * log(u1)) * cos(2.0 * M_PI * u2);
        double st = s0 * exp((r - 0.5 * sigma * sigma) * t + sigma * sqrt(t) * z);
        double payoff = is_call ? (st > k ? st - k : 0.0) : (st < k ? k - st : 0.0);
        sum += payoff;
    }
    return exp(-r * t) * sum / n;
}

int main(void) {
    int failed = 0;

    mc_seed(42);
    double pi_est = 4.0 * mc_integrate_2d(
        (double (*)(double, double))0, 0.0, 1.0, 0.0, 1.0, 1000000
    );
    (void)pi_est;

    double integral = mc_integrate(
        (double (*)(double))0, 0.0, 1.0, 1000000
    );
    (void)integral;

    return 0;
}
