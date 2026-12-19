#include <skynet/sim_timestep.h>
#include <stdlib.h>
#include <string.h>

struct sim_timestep_ctx {
    sim_timestep_state_t state;
};

int sim_timestep_init(sim_timestep_ctx_t **ctx, uint64_t dt_ns)
{
    if (!ctx || dt_ns == 0)
        return -1;

    sim_timestep_ctx_t *c = calloc(1, sizeof(*c));
    if (!c)
        return -1;

    c->state.dt_ns = dt_ns;
    c->state.step_count = 0;
    c->state.t_ns = 0;

    *ctx = c;
    return 0;
}

void sim_timestep_fini(sim_timestep_ctx_t *ctx)
{
    free(ctx);
}

int sim_timestep_run(sim_timestep_ctx_t *ctx, uint64_t max_steps,
                     sim_timestep_fn_t fn, void *user)
{
    if (!ctx || !fn)
        return -1;

    for (uint64_t i = 0; i < max_steps; i++) {
        int rc = fn(user, &ctx->state);
        if (rc != 0)
            return rc;

        ctx->state.step_count++;
        ctx->state.t_ns += ctx->state.dt_ns;
    }
    return 0;
}

int sim_timestep_step(sim_timestep_ctx_t *ctx, sim_timestep_fn_t fn, void *user)
{
    if (!ctx || !fn)
        return -1;

    int rc = fn(user, &ctx->state);
    if (rc != 0)
        return rc;

    ctx->state.step_count++;
    ctx->state.t_ns += ctx->state.dt_ns;
    return 0;
}

const sim_timestep_state_t *sim_timestep_state(const sim_timestep_ctx_t *ctx)
{
    return ctx ? &ctx->state : NULL;
}

void sim_timestep_reset(sim_timestep_ctx_t *ctx)
{
    if (ctx) {
        ctx->state.step_count = 0;
        ctx->state.t_ns = 0;
    }
}
