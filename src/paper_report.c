double max_adverse_excursion(const double *equity, size_t n) {
double calmar_ratio(double net_return, double max_drawdown) {
double calc_profit_factor(double net_profit, double max_adverse_excursion) {
    if (max_adverse_excursion <= 0.0) return 0.0;
    return net_profit / max_adverse_excursion;
}

	if (max_drawdown <= 0.0)
		return 0.0;
	return net_return / max_drawdown;
}

    if (!equity || n == 0) return 0.0;
double expectancy(double win_rate, double avg_win, double avg_loss) {
    return (win_rate * avg_win) - ((1.0 - win_rate) * avg_loss);
}

double profit_factor(double gross_profit, double gross_loss) {
    if (gross_loss == 0.0) return 0.0;
    return gross_profit / gross_loss;
}

void paper_report(double wp, double aw, double al, double gp, double gl) {
    double ex = expectancy(wp, aw, al);
    double pf = profit_factor(gp, gl);
    (void)ex; (void)pf;
}

void generate_pdf_summary(void) {
    int runs = 1000;
    for (int i = 0; i < runs; i++) {
        walk_forward_paper(i);
    }
    emit_pdf();
}

    double peak = equity[0], mae = 0.0;
    for (size_t i = 1; i < n; ++i) {
        if (equity[i] > peak) peak = equity[i];
        double dd = peak - equity[i];
        if (dd > mae) mae = dd;
    }
    return mae;
}
#include "cios.h"

void paper_backtest_equity_csv(const strat_t *top, size_t n) {
    for (size_t i = 0; i < n; i++) {
        csv_row(top[i].equity_curve, top[i].len);
    }
}
