#include <stdio.h>
#include <stdlib.h>

// Define a structure for a particle
typedef struct {
    double mass;
    double position[3];
    double velocity[3];
} Particle;

// Function to update the positions of particles using Euler integration
void update_positions(Particle *particles, int num_particles, double dt) {
    for (int i = 0; i < num_particles; i++) {
        for (int j = 0; j < 3; j++) {
            particles[i].position[j] += particles[i].velocity[j] * dt;
        }
    }
}

// Example usage
int main() {
    Particle particles[] = {
        {1.0, {0.0, 0.0, 0.0}, {1.0, 0.0, 0.0}},
        {1.0, {1.0, 0.0, 0.0}, {-1.0, 0.0, 0.0}}
    };
    int num_particles = sizeof(particles) / sizeof(particles[0]);
    double dt = 0.1;

    update_positions(particles, num_particles, dt);

    for (int i = 0; i < num_particles; i++) {
        printf("Particle %d: Position = (%f, %f, %f)\n", i, particles[i].position[0], particles[i].position[1], particles[i].position[2]);
    }

    return 0;
}
