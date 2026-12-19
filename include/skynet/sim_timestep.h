#ifndef SKYNET_SIM_TIMESTEP_H
#define SKYNET_SIM_TIMESTEP_H

#include <stdint.h>
#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef struct sim_timestep_ctx sim_timestep_ctx_t;

typedef struct {
    uint64_t step_count;
    uint64_t dt_ns;
    uint64_t t_ns;
} sim_timestep_state_t;

typedef int (*sim_timestep_fn_t)(void *user, const sim_timestep_state_t *st);

int sim_timestep_init(sim_timestep_ctx_t **ctx, uint64_t dt_ns);
void sim_timestep_fini(sim_timestep_ctx_t *ctx);

int sim_timestep_run(sim_timestep_ctx_t *ctx, uint64_t max_steps,
                     sim_timestep_fn_t fn, void *user);

int sim_timestep_step(sim_timestep_ctx_t *ctx, sim_timestep_fn_t fn, void *user);

const sim_timestep_state_t *sim_timestep_state(const sim_timestep_ctx_t *ctx);

void sim_timestep_reset(sim_timestep_ctx_t *ctx);

#ifdef __cplusplus
}
#endif

#endif
