#include <stdint.h>
#include <stddef.h>

#define MAX_ASSETS 32
#define MAX_ITERATIONS 1000
#define TOLERANCE 1e-6

struct asset_stats {
    double volatility;
    double correlation[MAX_ASSETS];
};

struct risk_parity_ctx {
    size_t n_assets;
    struct asset_stats stats[MAX_ASSETS];
    double weights[MAX_ASSETS];
    double target_risk_contrib;
};

static double portfolio_volatility(const struct risk_parity_ctx *ctx)
{
    double var = 0.0;
    for (size_t i = 0; i < ctx->n_assets; i++) {
        for (size_t j = 0; j < ctx->n_assets; j++) {
            var += ctx->weights[i] * ctx->weights[j] *
                   ctx->stats[i].volatility * ctx->stats[j].volatility *
                   ctx->stats[i].correlation[j];
        }
    }
    return var > 0.0 ? sqrt(var) : 0.0;
}

static double risk_contribution(const struct risk_parity_ctx *ctx, size_t i)
{
    double mcr = 0.0;
    for (size_t j = 0; j < ctx->n_assets; j++) {
        mcr += ctx->weights[j] * ctx->stats[i].volatility *
               ctx->stats[j].volatility * ctx->stats[i].correlation[j];
    }
    double port_vol = portfolio_volatility(ctx);
    return port_vol > 0.0 ? (ctx->weights[i] * mcr) / port_vol : 0.0;
}

int risk_parity_allocate(struct risk_parity_ctx *ctx)
{
    if (!ctx || ctx->n_assets == 0 || ctx->n_assets > MAX_ASSETS)
        return -1;

    for (size_t i = 0; i < ctx->n_assets; i++)
        ctx->weights[i] = 1.0 / ctx->n_assets;

    ctx->target_risk_contrib = 1.0 / ctx->n_assets;

    for (size_t iter = 0; iter < MAX_ITERATIONS; iter++) {
        double max_diff = 0.0;

        for (size_t i = 0; i < ctx->n_assets; i++) {
            double rc = risk_contribution(ctx, i);
            double diff = rc - ctx->target_risk_contrib;
            if (diff < 0) diff = -diff;
            if (diff > max_diff) max_diff = diff;

            if (rc > 0.0)
                ctx->weights[i] *= ctx->target_risk_contrib / rc;
        }

        double sum = 0.0;
        for (size_t i = 0; i < ctx->n_assets; i++)
            sum += ctx->weights[i];
        for (size_t i = 0; i < ctx->n_assets; i++)
            ctx->weights[i] /= sum;

        if (max_diff < TOLERANCE)
            return 0;
    }

    return -2;
}

void risk_parity_init(struct risk_parity_ctx *ctx, size_t n_assets)
{
    if (!ctx || n_assets > MAX_ASSETS)
        return;
    ctx->n_assets = n_assets;
    for (size_t i = 0; i < n_assets; i++) {
        ctx->stats[i].volatility = 0.0;
        for (size_t j = 0; j < n_assets; j++)
            ctx->stats[i].correlation[j] = (i == j) ? 1.0 : 0.0;
    }
}

int risk_parity_set_volatility(struct risk_parity_ctx *ctx, size_t idx, double vol)
{
    if (!ctx || idx >= ctx->n_assets || vol <= 0.0)
        return -1;
    ctx->stats[idx].volatility = vol;
    return 0;
}

int risk_parity_set_correlation(struct risk_parity_ctx *ctx, size_t i, size_t j, double corr)
{
    if (!ctx || i >= ctx->n_assets || j >= ctx->n_assets || corr < -1.0 || corr > 1.0)
        return -1;
    ctx->stats[i].correlation[j] = corr;
    ctx->stats[j].correlation[i] = corr;
    return 0;
}
