#include <stdint.h>
#include <stdbool.h>

typedef struct {
    float density;
    float velocity;
    float pressure;
} FluidState;

typedef struct {
    FluidState state;
    uint32_t step;
} SkynetFluidSim;

void skynet_fluid_init(SkynetFluidSim *sim, float rho0, float v0, float p0) {
    sim->state.density = rho0;
    sim->state.velocity = v0;
    sim->state.pressure = p0;
    sim->step = 0;
}

void skynet_fluid_step(SkynetFluidSim *sim, float dt) {
    if (dt <= 0.0f) return;
    
    float gamma = 1.4f;
    float c2 = gamma * sim->state.pressure / sim->state.density;
    
    sim->state.velocity += (sim->state.pressure / sim->state.density) * dt;
    sim->state.density += sim->state.density * sim->state.velocity * dt;
    sim->state.pressure += c2 * sim->state.density * dt;
    
    sim->step++;
}

bool skynet_fluid_is_stable(const SkynetFluidSim *sim) {
    return sim->state.density > 0.0f && sim->state.pressure > 0.0f;
}

int main(void) {
    SkynetFluidSim sim;
    skynet_fluid_init(&sim, 1.225f, 0.0f, 101325.0f);
    
    for (int i = 0; i < 10; i++) {
        skynet_fluid_step(&sim, 0.01f);
    }
    
    return skynet_fluid_is_stable(&sim) ? 0 : 1;
}
