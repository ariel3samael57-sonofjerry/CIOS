/* Minimal Kalman filter for 1‑D sensor fusion.
 * No external dependencies, suitable for freestanding C11 kernels.
 * The filter maintains an estimate of the true value and its error covariance.
 * q – process noise covariance (model uncertainty)
 * r – measurement noise covariance (sensor uncertainty)
 */

struct kalman_state {
    double estimate;      /* Current estimate of the true value */
    double error_cov;     /* Current error covariance */
    double q;             /* Process noise covariance */
    double r;             /* Measurement noise covariance */
};

/* Initialise a Kalman filter state.
 *   init_est   – initial estimate (e.g., first measurement)
 *   init_err   – initial error covariance (large if unknown)
 *   proc_noise – process noise covariance (q)
 *   meas_noise – measurement noise covariance (r)
 * Returns a fully initialised struct.
 */
static inline struct kalman_state kalman_init(double init_est,
                                               double init_err,
                                               double proc_noise,
                                               double meas_noise)
{
    struct kalman_state ks;
    ks.estimate   = init_est;
    ks.error_cov  = init_err;
    ks.q          = proc_noise;
    ks.r          = meas_noise;
    return ks;
}

/* Perform a single update with a new measurement.
 *   ks   – pointer to the filter state
 *   meas – new sensor measurement
 * Returns the updated estimate.
 */
static inline double kalman_update(struct kalman_state *ks, double meas)
{
    /* Prediction step */
    ks->error_cov += ks->q;

    /* Update step */
    double kalman_gain = ks->error_cov / (ks->error_cov + ks->r);
    ks->estimate += kalman_gain * (meas - ks->estimate);
    ks->error_cov = (1.0 - kalman_gain) * ks->error_cov;

    return ks->estimate;
}

/* Expose symbols for external linkage (kernel may use static linking). */
__attribute__((visibility("default")))
struct kalman_state kalman_fusion_init(double init_est,
                                       double init_err,
                                       double proc_noise,
                                       double meas_noise)
{
    return kalman_init(init_est, init_err, proc_noise, meas_noise);
}

__attribute__((visibility("default")))
double kalman_fusion_update(struct kalman_state *state, double measurement)
{
    return kalman_update(state, measurement);
}

/* End of kalman_fusion.c */
