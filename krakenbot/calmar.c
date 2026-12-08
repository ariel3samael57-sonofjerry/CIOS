#include "report.h"

double calmar_ratio(double ann_return, double max_dd) {
    if (max_dd <= 0.0) return 0.0;
    return ann_return / max_dd;
}

void paper_kraken_report(double ret, double dd) {
    double c = calmar_ratio(ret, dd);
    emit_metric("calmar", c);
}
#include "fitness.h"

double calmar_ratio(double ret, double max_dd) {
	if (max_dd <= 0.0) return 0.0;
	return ret / max_dd;
}

double multiobj_fitness(double sharpe, double sortino, double calmar) {
	return 0.4*sharpe + 0.4*sortino + 0.2*calmar;
}
