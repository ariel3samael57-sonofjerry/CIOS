/* SEAL statistical hypothesis testing - freestanding C11 */
#include <seal/stats/hypothesis.h>
#include <seal/stats/math.h>
#include <stddef.h>

/* Approximation of inverse CDF for t-distribution (Student's t) */
static double tinv_approx(double p, int df)
{
    if (df <= 0) return 0.0;
    if (p <= 0.0) return -1e10;
    if (p >= 1.0) return 1e10;

    double x = seal_stats_norminv(p);
    if (df > 30) return x;

    double a = 1.0 / (4.0 * df);
    double b = 1.0 / (2.0 * df);
    double c = x * x;
    return x + (x * c + x) * a + (5.0 * x * c * c + 16.0 * x * c + 3.0 * x) * b * b / 24.0;
}

/* Approximation of inverse CDF for chi-square distribution */
static double chisqinv_approx(double p, int df)
{
    if (df <= 0) return 0.0;
    if (p <= 0.0) return 0.0;
    if (p >= 1.0) return 1e10;

    double x = seal_stats_norminv(p);
    double df_d = (double)df;
    double c = 2.0 / (9.0 * df_d);
    double v = 1.0 - c + x * seal_sqrt(c);
    return df_d * v * v * v;
}

/* One-sample t-test: test if sample mean differs from mu0 */
int seal_stats_ttest_one(const double *sample, size_t n, double mu0,
                         double *t_stat, double *p_value)
{
    if (!sample || n < 2 || !t_stat || !p_value) return -1;

    double mean = 0.0;
    for (size_t i = 0; i < n; i++) mean += sample[i];
    mean /= n;

    double var = 0.0;
    for (size_t i = 0; i < n; i++) {
        double d = sample[i] - mean;
        var += d * d;
    }
    var /= (n - 1);

    if (var <= 0.0) return -1;

    double se = seal_sqrt(var / n);
    *t_stat = (mean - mu0) / se;

    int df = (int)n - 1;
    double p = seal_stats_tcdf(*t_stat, df);
    *p_value = 2.0 * (p < 0.5 ? p : 1.0 - p);

    return 0;
}

/* Two-sample t-test (equal variance assumed) */
int seal_stats_ttest_two(const double *sample1, size_t n1,
                         const double *sample2, size_t n2,
                         double *t_stat, double *p_value)
{
    if (!sample1 || !sample2 || n1 < 2 || n2 < 2 || !t_stat || !p_value) return -1;

    double mean1 = 0.0, mean2 = 0.0;
    for (size_t i = 0; i < n1; i++) mean1 += sample1[i];
    for (size_t i = 0; i < n2; i++) mean2 += sample2[i];
    mean1 /= n1;
    mean2 /= n2;

    double var1 = 0.0, var2 = 0.0;
    for (size_t i = 0; i < n1; i++) {
        double d = sample1[i] - mean1;
        var1 += d * d;
    }
    for (size_t i = 0; i < n2; i++) {
        double d = sample2[i] - mean2;
        var2 += d * d;
    }
    var1 /= (n1 - 1);
    var2 /= (n2 - 1);

    double pooled_var = ((n1 - 1) * var1 + (n2 - 1) * var2) / (n1 + n2 - 2);
    if (pooled_var <= 0.0) return -1;

    double se = seal_sqrt(pooled_var * (1.0 / n1 + 1.0 / n2));
    *t_stat = (mean1 - mean2) / se;

    int df = (int)(n1 + n2 - 2);
    double p = seal_stats_tcdf(*t_stat, df);
    *p_value = 2.0 * (p < 0.5 ? p : 1.0 - p);

    return 0;
}

/* Paired t-test */
int seal_stats_ttest_paired(const double *sample1, const double *sample2,
                            size_t n, double *t_stat, double *p_value)
{
    if (!sample1 || !sample2 || n < 2 || !t_stat || !p_value) return -1;

    double mean_diff = 0.0;
    for (size_t i = 0; i < n; i++) mean_diff += sample1[i] - sample2[i];
    mean_diff /= n;

    double var_diff = 0.0;
    for (size_t i = 0; i < n; i++) {
        double d = (sample1[i] - sample2[i]) - mean_diff;
        var_diff += d * d;
    }
    var_diff /= (n - 1);

    if (var_diff <= 0.0) return -1;

    double se = seal_sqrt(var_diff / n);
    *t_stat = mean_diff / se;

    int df = (int)n - 1;
    double p = seal_stats_tcdf(*t_stat, df);
    *p_value = 2.0 * (p < 0.5 ? p : 1.0 - p);

    return 0;
}

/* Chi-square goodness-of-fit test */
int seal_stats_chisq_gof(const double *observed, const double *expected,
                         size_t k, double *chisq_stat, double *p_value)
{
    if (!observed || !expected || k < 1 || !chisq_stat || !p_value) return -1;

    double stat = 0.0;
    int df = 0;
    for (size_t i = 0; i < k; i++) {
        if (expected[i] <= 0.0) return -1;
        double diff = observed[i] - expected[i];
        stat += diff * diff / expected[i];
        if (observed[i] > 0.0) df++;
    }
    df -= 1;
    if (df <= 0) return -1;

    *chisq_stat = stat;
    *p_value = 1.0 - seal_stats_chisqcdf(stat, df);
    return 0;
}

/* Chi-square test of independence (2x2 or RxC contingency table) */
int seal_stats_chisq_indep(const double *table, size_t rows, size_t cols,
                           double *chisq_stat, double *p_value)
{
    if (!table || rows < 2 || cols < 2 || !chisq_stat || !p_value) return -1;

    double *row_totals = (double *)seal_alloc(rows * sizeof(double));
    double *col_totals = (double *)seal_alloc(cols * sizeof(double));
    if (!row_totals || !col_totals) {
        seal_free(row_totals);
        seal_free(col_totals);
        return -1;
    }

    double grand_total = 0.0;
    for (size_t i = 0; i < rows; i++) row_totals[i] = 0.0;
    for (size_t j = 0; j < cols; j++) col_totals[j] = 0.0;

    for (size_t i = 0; i < rows; i++) {
        for (size_t j = 0; j < cols; j++) {
            double val = table[i * cols + j];
            if (val < 0.0) {
                seal_free(row_totals);
                seal_free(col_totals);
                return -1;
            }
            row_totals[i] += val;
            col_totals[j] += val;
            grand_total += val;
        }
    }

    if (grand_total <= 0.0) {
        seal_free(row_totals);
        seal_free(col_totals);
        return -1;
    }

    double stat = 0.0;
    for (size_t i = 0; i < rows; i++) {
        for (size_t j = 0; j < cols; j++) {
            double expected = row_totals[i] * col_totals[j] / grand_total;
            if (expected <= 0.0) continue;
            double diff = table[i * cols + j] - expected;
            stat += diff * diff / expected;
        }
    }

    int df = (int)((rows - 1) * (cols - 1));
    *chisq_stat = stat;
    *p_value = 1.0 - seal_stats_chisqcdf(stat, df);

    seal_free(row_totals);
    seal_free(col_totals);
    return 0;
}

/* Critical value for t-test (two-tailed) */
double seal_stats_t_critical(double alpha, int df)
{
    if (alpha <= 0.0 || alpha >= 1.0 || df <= 0) return 0.0;
    return tinv_approx(1.0 - alpha / 2.0, df);
}

/* Critical value for chi-square test (right-tailed) */
double seal_stats_chisq_critical(double alpha, int df)
{
    if (alpha <= 0.0 || alpha >= 1.0 || df <= 0) return 0.0;
    return chisqinv_approx(1.0 - alpha, df);
}
