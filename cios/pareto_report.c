#include "cios.h"

void pareto_report(int n, double *fit, double *div) {
    for (int i = 0; i < n; i++) {
        if (fit[i] > 0.0 && div[i] > 0.0)
            cios_pdf_emit(fit[i], div[i]);
    }
}
