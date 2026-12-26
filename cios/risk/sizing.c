#include <math.h>
#include <string.h>

#define MAX_ASSETS 8

typedef struct {
    int n;
    double cov[MAX_ASSETS][MAX_ASSETS];
    double vol_target;
} PortfolioConfig;

typedef struct {
    double weights[MAX_ASSETS];
} SizingResult;

int cios_paper_size(const PortfolioConfig *cfg, SizingResult *out) {
    if (!cfg || !out || cfg->n <= 0 || cfg->n > MAX_ASSETS || cfg->vol_target <= 0.0) return -1;

    double port_var = 0.0;
    for (int i = 0; i < cfg->n; i++) {
        for (int j = 0; j < cfg->n; j++) {
            port_var += cfg->cov[i][j];
        }
    }

    if (port_var <= 0.0) return -1;

    double port_vol = sqrt(port_var);
    double scale = cfg->vol_target / port_vol;

    for (int i = 0; i < cfg->n; i++) {
        out->weights[i] = scale;
    }

    for (int i = cfg->n; i < MAX_ASSETS; i++) {
        out->weights[i] = 0.0;
    }

    return 0;
}

int cios_paper_size_test(void) {
    PortfolioConfig cfg = { .n = 2, .vol_target = 0.10 };
    cfg.cov[0][0] = 0.04; cfg.cov[0][1] = 0.01;
    cfg.cov[1][0] = 0.01; cfg.cov[1][1] = 0.09;
    SizingResult res;
    return cios_paper_size(&cfg, &res);
}
