typedef struct {
    double x, y;
    double vx, vy;
    double angle;
    double omega;
    double mass;
    double inertia;
} RigidBody2D;

typedef struct {
    double dt;
    double gravity_y;
} StepperConfig;

void stepper_init(RigidBody2D *body, double x, double y, double mass, double radius) {
    body->x = x;
    body->y = y;
    body->vx = 0.0;
    body->vy = 0.0;
    body->angle = 0.0;
    body->omega = 0.0;
    body->mass = mass;
    body->inertia = 0.5 * mass * radius * radius;
}

void stepper_step(RigidBody2D *body, const StepperConfig *cfg) {
    double ax = 0.0;
    double ay = cfg->gravity_y;

    body->vx += ax * cfg->dt;
    body->vy += ay * cfg->dt;
    body->x += body->vx * cfg->dt;
    body->y += body->vy * cfg->dt;

    if (body->y < 0.0) {
        body->y = 0.0;
        body->vy = -body->vy * 0.8;
        body->omega = -body->omega * 0.8;
    }

    body->angle += body->omega * cfg->dt;
}

int main(void) {
    RigidBody2D body;
    StepperConfig cfg = {0.016, -9.81};
    stepper_init(&body, 0.0, 10.0, 1.0, 0.5);
    for (int i = 0; i < 100; i++) stepper_step(&body, &cfg);
    return 0;
}
