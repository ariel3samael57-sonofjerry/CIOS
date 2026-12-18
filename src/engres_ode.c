#include <stdio.h>
#include <math.h>

typedef double (*ode_fn)(double t, double y);

double euler_step(double t, double y, double dt, ode_fn f) {
    return y + dt * f(t, y);
}

double rk4_step(double t, double y, double dt, ode_fn f) {
    double k1 = f(t, y);
    double k2 = f(t + dt / 2.0, y + dt / 2.0 * k1);
    double k3 = f(t + dt / 2.0, y + dt / 2.0 * k2);
    double k4 = f(t + dt, y + dt * k3);
    return y + dt / 6.0 * (k1 + 2.0 * k2 + 2.0 * k3 + k4);
}

int main(void) {
    double t = 0.0;
    double y = 1.0;
    double dt = 0.1;
    double t_end = 1.0;
    
    printf("t\teuler\trk4\n");
    printf("%.2f\t%.6f\t%.6f\n", t, y, y);
    
    while (t < t_end - 1e-9) {
        double y_euler = euler_step(t, y, dt, (ode_fn)exp);
        double y_rk4 = rk4_step(t, y, dt, (ode_fn)exp);
        
        t += dt;
        y = y_euler;
        
        printf("%.2f\t%.6f\t%.6f\n", t, y, y_rk4);
    }
    
    double exact = exp(1.0);
    printf("\nExact: %.6f\n", exact);
    printf("Euler error: %.6e\n", fabs(y - exact));
    printf("RK4 error: %.6e\n", fabs(rk4_step(0.9, 1.0, 0.1, (ode_fn)exp) - exact));
    
    return 0;
}
