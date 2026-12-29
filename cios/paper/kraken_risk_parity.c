#include <math.h>
#include <string.h>
#include <stdio.h>

#define MAX_ASSETS 4

typedef struct {
    double vol;
    double cov[MAX_ASSETS][MAX_ASSETS];
} AssetData;

int kraken_risk_parity(const AssetData *assets, int n, double *weights) {
    if (n <= 0 || n > MAX_ASSETS) return -1;
    if (!assets || !weights) return -1;

    for (int i = 0; i < n; i++) {
        if (assets[i].vol <= 0.0) return -1;
    }

    double w[MAX_ASSETS];
    for (int i = 0; i < n; i++) w[i] = 1.0 / assets[i].vol;

    double sum_w = 0.0;
    for (int i = 0; i < n; i++) sum_w += w[i];
    for (int i = 0; i < n; i++) w[i] /= sum_w;

    for (int iter = 0; iter < 1000; iter++) {
        double port_vol_sq = 0.0;
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < n; j++) {
                port_vol_sq += w[i] * w[j] * assets[i].cov[i][j];
            }
        }

        if (port_vol_sq <= 0.0) return -1;
        double port_vol = sqrt(port_vol_sq);

        double risk_contrib[MAX_ASSETS];
        for (int i = 0; i < n; i++) {
            double marginal = 0.0;
            for (int j = 0; j < n; j++) {
                marginal += w[j] * assets[i].cov[i][j];
            }
            risk_contrib[i] = w[i] * marginal / port_vol;
        }

        double max_rc = 0.0;
        for (int i = 0; i < n; i++) {
            if (risk_contrib[i] > max_rc) max_rc = risk_contrib[i];
        }

        if (max_rc < 1e-12) return -1;

        double max_diff = 0.0;
        for (int i = 0; i < n; i++) {
            double diff = fabs(risk_contrib[i] - max_rc);
            if (diff > max_diff) max_diff = diff;
        }

        if (max_diff < 1e-8) break;

        for (int i = 0; i < n; i++) {
            w[i] *= (max_rc / risk_contrib[i]);
        }

        sum_w = 0.0;
        for (int i = 0; i < n; i++) sum_w += w[i];
        for (int i = 0; i < n; i++) w[i] /= sum_w;
    }

    for (int i = 0; i < n; i++) {
        weights[i] = w[i];
    }

    return 0;
}

#ifdef CIOS_TEST

#include <assert.h>

void test_risk_parity_equal_vol() {
    AssetData assets[2];
    memset(assets, 0, sizeof(assets));
    assets[0].vol = 0.2;
    assets[1].vol = 0.2;
    assets[0].cov[0][0] = 0.04;
    assets[0].cov[0][1] = 0.0;
    assets[0].cov[1][0] = 0.0;
    assets[0].cov[1][1] = 0.04;
    assets[1].cov[0][0] = 0.04;
    assets[1].cov[0][1] = 0.0;
    assets[1].cov[1][0] = 0.0;
    assets[1].cov[1][1] = 0.04;

    double weights[2];
    int rc = kraken_risk_parity(assets, 2, weights);
    assert(rc == 0);
    assert(fabs(weights[0] - 0.5) < 1e-6);
    assert(fabs(weights[1] - 0.5) < 1e-6);
}

void test_risk_parity_diff_vol() {
    AssetData assets[2];
    memset(assets, 0, sizeof(assets));
    assets[0].vol = 0.1;
    assets[1].vol = 0.3;
    assets[0].cov[0][0] = 0.01;
    assets[0].cov[0][1] = 0.0;
    assets[0].cov[1][0] = 0.0;
    assets[0].cov[1][1] = 0.09;
    assets[1].cov[0][0] = 0.01;
    assets[1].cov[0][1] = 0.0;
    assets[1].cov[1][0] = 0.0;
    assets[1].cov[1][1] = 0.09;

    double weights[2];
    int rc = kraken_risk_parity(assets, 2, weights);
    assert(rc == 0);
    assert(weights[0] > weights[1]);
    assert(fabs(weights[0] + weights[1] - 1.0) < 1e-6);
}

void test_risk_parity_invalid() {
    AssetData assets[1];
    memset(assets, 0, sizeof(assets));
    assets[0].vol = 0.0;
    double weights[1];
    int rc = kraken_risk_parity(assets, 1, weights);
    assert(rc == -1);
}

int main() {
    test_risk_parity_equal_vol();
    test_risk_parity_diff_vol();
    test_risk_parity_invalid();
    printf("All tests passed\n");
    return 0;
}

#endif
