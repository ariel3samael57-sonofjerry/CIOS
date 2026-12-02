#include <stdint.h>
#include <stddef.h>

typedef struct {
    double peak;
    double max_dd;
    int initialized;
} DrawdownSim;

void drawdown_sim_init(DrawdownSim *sim, double initial_equity) {
    sim->peak = initial_equity;
    sim->max_dd = 0.0;
    sim->initialized = 1;
}

double drawdown_sim_update(DrawdownSim *sim, double current_equity) {
    if (!sim->initialized) return -1.0;

    if (current_equity > sim->peak) {
        sim->peak = current_equity;
    }

    if (sim->peak > 0.0) {
        double current_dd = (sim->peak - current_equity) / sim->peak;
        if (current_dd > sim->max_dd) {
            sim->max_dd = current_dd;
        }
    }

    return sim->max_dd;
}

double drawdown_sim_get_max_dd(const DrawdownSim *sim) {
    if (!sim->initialized) return -1.0;
    return sim->max_dd;
}

void drawdown_sim_reset(DrawdownSim *sim, double initial_equity) {
    drawdown_sim_init(sim, initial_equity);
}

int drawdown_sim_is_breached(const DrawdownSim *sim, double threshold) {
    if (!sim->initialized) return 0;
    return sim->max_dd >= threshold;
}
