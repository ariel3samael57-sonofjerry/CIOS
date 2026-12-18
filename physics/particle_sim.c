// 2D particle physics simulator (freestanding C11)
// No external dependencies, suitable for kernel use.

typedef struct {
    float x;
    float y;
    float vx;
    float vy;
    float mass;
} Particle;

// Simple Euler integration with constant gravity.
// particles: array of Particle
// count: number of particles
// dt: time step in seconds
static inline void simulate_step(Particle *particles, unsigned int count, float dt)
{
    const float g = -9.81f; // gravity acceleration (m/s^2) downwards
    for (unsigned int i = 0; i < count; ++i) {
        Particle *p = &particles[i];
        // Apply gravity to vertical velocity
        p->vy += g * dt;
        // Update position
        p->x += p->vx * dt;
        p->y += p->vy * dt;
    }
}

// Expose symbols for external linkage
__attribute__((visibility("default"))) void physics_simulate_step(Particle *particles, unsigned int count, float dt)
{
    simulate_step(particles, count, dt);
}
