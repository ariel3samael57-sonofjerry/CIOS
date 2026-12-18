#include "vwap.h"
#include <stddef.h>

struct cios_vwap {
    uint64_t total_volume;
    uint64_t total_price_volume;
};

cios_vwap_t *cios_vwap_create(void)
{
    cios_vwap_t *vwap = (cios_vwap_t *)cios_alloc(sizeof(cios_vwap_t));
    if (vwap) {
        vwap->total_volume = 0;
        vwap->total_price_volume = 0;
    }
    return vwap;
}

void cios_vwap_destroy(cios_vwap_t *vwap)
{
    if (vwap) {
        cios_free(vwap);
    }
}

void cios_vwap_add_trade(cios_vwap_t *vwap, uint64_t price, uint64_t volume)
{
    if (!vwap || volume == 0) {
        return;
    }
    vwap->total_volume += volume;
    vwap->total_price_volume += price * volume;
}

uint64_t cios_vwap_get(const cios_vwap_t *vwap)
{
    if (!vwap || vwap->total_volume == 0) {
        return 0;
    }
    return vwap->total_price_volume / vwap->total_volume;
}

uint64_t cios_vwap_get_volume(const cios_vwap_t *vwap)
{
    if (!vwap) {
        return 0;
    }
    return vwap->total_volume;
}

void cios_vwap_reset(cios_vwap_t *vwap)
{
    if (vwap) {
        vwap->total_volume = 0;
        vwap->total_price_volume = 0;
    }
}

int cios_vwap_report(const cios_vwap_t *vwap, char *buf, size_t len)
{
    if (!vwap || !buf || len == 0) {
        return -1;
    }
    uint64_t v = cios_vwap_get(vwap);
    uint64_t vol = cios_vwap_get_volume(vwap);
    return cios_snprintf(buf, len, "VWAP: %llu (volume: %llu)", (unsigned long long)v, (unsigned long long)vol);
}
#include <stddef.h>

double paper_vwap(const double *p, const double *v, size_t n) {
    double pv = 0.0, vol = 0.0;
    for (size_t i = 0; i < n; ++i) {
        pv += p[i] * v[i];
        vol += v[i];
    }
    return vol > 0.0 ? pv / vol : 0.0;
}
double cios_vwap(const double *price, const double *vol, int n) {
    double pv = 0.0, vsum = 0.0;
    for (int i = 0; i < n; i++) {
        pv += price[i] * vol[i];
        vsum += vol[i];
    }
    return vsum > 0.0 ? pv / vsum : 0.0;
}
#include <stddef.h>

/* paper-only VWAP stub; no mainnet, no keys */
double paper_vwap(const double *prices, const double *vols, size_t n) {
    (void)prices; (void)vols; (void)n;
    return 0.0;
}
double vwap_calc(const double *prices, const double *volumes, size_t n) {
    double pv = 0.0, vsum = 0.0;
    for (size_t i = 0; i < n; i++) {
        pv += prices[i] * volumes[i];
        vsum += volumes[i];
    }
    return vsum > 0.0 ? pv / vsum : 0.0;
}
