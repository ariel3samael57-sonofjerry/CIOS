#include <math.h>

typedef struct {
    double r;
    int parallel;
} Resistor;

double solve_resistor_network(const Resistor *net, int n) {
    if (n <= 0) return 0.0;

    double total = net[0].r;
    for (int i = 1; i < n; i++) {
        if (net[i].parallel) {
            if (total == 0.0) {
                total = net[i].r;
            } else {
                total = (total * net[i].r) / (total + net[i].r);
            }
        } else {
            total += net[i].r;
        }
    }
    return total;
}

int main(void) {
    Resistor net[] = {
        {100.0, 0},
        {200.0, 1},
        {300.0, 0}
    };
    int n = sizeof(net) / sizeof(net[0]);
    double result = solve_resistor_network(net, n);
    if (result < 0.0) return 1;
    return 0;
}
