// Simple PID controller simulator for SEAL kernel (freestanding C11)
// No external dependencies, suitable for testnet/paper simulation.
typedef struct {
    double kp;
    double ki;
    double kd;
    double setpoint;
    double integral;
    double prev_error;
    int first; // flag for first update
} PID;

// Initialize PID controller
static inline void pid_init(PID *pid, double kp, double ki, double kd, double setpoint) {
    pid->kp = kp;
    pid->ki = ki;
    pid->kd = kd;
    pid->setpoint = setpoint;
    pid->integral = 0.0;
    pid->prev_error = 0.0;
    pid->first = 1;
}

// Compute control output given current measurement and time step dt (seconds)
static inline double pid_update(PID *pid, double measurement, double dt) {
    double error = pid->setpoint - measurement;
    pid->integral += error * dt;
    double derivative = 0.0;
    if (!pid->first && dt > 0.0) {
        derivative = (error - pid->prev_error) / dt;
    }
    pid->first = 0;
    pid->prev_error = error;
    return pid->kp * error + pid->ki * pid->integral + pid->kd * derivative;
}

// Simple simulation step: apply control to a first-order plant y' = -a*y + b*u
static inline double simulate_step(double y, double u, double a, double b, double dt) {
    // Euler integration
    double dy = -a * y + b * u;
    return y + dy * dt;
}

// Example usage (to be called from test harness)
static inline double pid_simulate(double initial, double setpoint,
                                  double kp, double ki, double kd,
                                  double a, double b,
                                  double dt, int steps) {
    PID pid;
    pid_init(&pid, kp, ki, kd, setpoint);
    double y = initial;
    for (int i = 0; i < steps; ++i) {
        double u = pid_update(&pid, y, dt);
        y = simulate_step(y, u, a, b, dt);
    }
    return y;
}

