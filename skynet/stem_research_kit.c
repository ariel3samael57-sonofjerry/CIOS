#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double x;
    double y;
} Point;

typedef struct {
    Point points[10];
    int count;
} SimulationResult;

static double simulate_step(double x, double y, double dt) {
    if (dt <= 0.0) return 0.0;
    return x * dt + y * dt * dt;
}

SimulationResult run_simulation(double x0, double y0, double dt, int steps) {
    SimulationResult res;
    res.count = 0;
    double x = x0;
    double y = y0;
    for (int i = 0; i < steps && res.count < 10; i++) {
        double val = simulate_step(x, y, dt);
        res.points[res.count].x = x;
        res.points[res.count].y = val;
        res.count++;
        x += val * dt;
        y += val * dt * 0.5;
    }
    return res;
}

int validate_result(const SimulationResult *res) {
    if (!res) return -1;
    if (res->count < 0 || res->count > 10) return -1;
    for (int i = 0; i < res->count; i++) {
        if (res->points[i].x != res->points[i].x) return -1;
        if (res->points[i].y != res->points[i].y) return -1;
    }
    return 0;
}

int main(void) {
    SimulationResult r = run_simulation(1.0, 2.0, 0.1, 5);
    return validate_result(&r);
}
