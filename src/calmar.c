/* Calmar ratio integration for multi‑objective scoring */
/* Computes the Calmar ratio given an annualized return and maximum drawdown.
 * Returns 0.0 if max_drawdown is zero to avoid division by zero.
 */
double calmar_ratio(double annual_return, double max_drawdown) {
    if (max_drawdown == 0.0) {
        return 0.0;
    }
    return annual_return / max_drawdown;
}

/* Example score struct used by the evolve paper.  Extend as needed. */
typedef struct {
    double sharpe;
    double sortino;
    double calmar;
} multi_score_t;

/* Populate the Calmar field of a multi_score_t structure. */
void update_calmar_score(multi_score_t *score, double annual_return, double max_drawdown) {
    if (score == ((void*)0)) {
        return;
    }
    score->calmar = calmar_ratio(annual_return, max_drawdown);
}

/* End of Calmar ratio integration */
