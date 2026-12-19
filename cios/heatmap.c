#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

#define MAX_ASSETS 10
#define WINDOW 20

typedef struct {
    char name[16];
    double prices[WINDOW];
    int count;
} Asset;

static double mean(const double *arr, int n) {
    double sum = 0.0;
    for (int i = 0; i < n; i++) sum += arr[i];
    return sum / n;
}

static double stddev(const double *arr, int n, double m) {
    double sum = 0.0;
    for (int i = 0; i < n; i++) {
        double d = arr[i] - m;
        sum += d * d;
    }
    return sqrt(sum / n);
}

static double correlation(const double *a, const double *b, int n) {
    if (n < 2) return 0.0;
    double ma = mean(a, n);
    double mb = mean(b, n);
    double num = 0.0, den_a = 0.0, den_b = 0.0;
    for (int i = 0; i < n; i++) {
        double da = a[i] - ma;
        double db = b[i] - mb;
        num += da * db;
        den_a += da * da;
        den_b += db * db;
    }
    double den = sqrt(den_a * den_b);
    if (den == 0.0) return 0.0;
    return num / den;
}

static void print_heatmap(const Asset *assets, int n_assets) {
    printf("Rolling Correlation Heatmap (Window=%d)\n", WINDOW);
    printf("%-12s", "");
    for (int j = 0; j < n_assets; j++) {
        printf("%-12s", assets[j].name);
    }
    printf("\n");

    for (int i = 0; i < n_assets; i++) {
        printf("%-12s", assets[i].name);
        for (int j = 0; j < n_assets; j++) {
            if (i == j) {
                printf("%-12.2f", 1.0);
            } else {
                int n = assets[i].count < assets[j].count ? assets[i].count : assets[j].count;
                if (n < 2) {
                    printf("%-12s", "N/A");
                } else {
                    double corr = correlation(assets[i].prices, assets[j].prices, n);
                    printf("%-12.2f", corr);
                }
            }
        }
        printf("\n");
    }
}

int main(void) {
    Asset assets[MAX_ASSETS];
    int n_assets = 0;

    // Simulate paper Kraken data for 3 assets
    // BTC/USD
    strcpy(assets[0].name, "BTC/USD");
    double btc_prices[] = {40000.0, 40100.0, 40200.0, 40150.0, 40300.0,
                           40250.0, 40400.0, 40350.0, 40500.0, 40450.0,
                           40600.0, 40550.0, 40700.0, 40650.0, 40800.0,
                           40750.0, 40900.0, 40850.0, 41000.0, 40950.0};
    memcpy(assets[0].prices, btc_prices, sizeof(btc_prices));
    assets[0].count = WINDOW;
    n_assets++;

    // ETH/USD
    strcpy(assets[1].name, "ETH/USD");
    double eth_prices[] = {2000.0, 2010.0, 2020.0, 2015.0, 2030.0,
                           2025.0, 2040.0, 2035.0, 2050.0, 2045.0,
                           2060.0, 2055.0, 2070.0, 2065.0, 2080.0,
                           2075.0, 2090.0, 2085.0, 2100.0, 2095.0};
    memcpy(assets[1].prices, eth_prices, sizeof(eth_prices));
    assets[1].count = WINDOW;
    n_assets++;

    // XRP/USD
    strcpy(assets[2].name, "XRP/USD");
    double xrp_prices[] = {0.50, 0.51, 0.52, 0.515, 0.53,
                           0.525, 0.54, 0.535, 0.55, 0.545,
                           0.56, 0.555, 0.57, 0.565, 0.58,
                           0.575, 0.59, 0.585, 0.60, 0.595};
    memcpy(assets[2].prices, xrp_prices, sizeof(xrp_prices));
    assets[2].count = WINDOW;
    n_assets++;

    print_heatmap(assets, n_assets);

    return 0;
}
