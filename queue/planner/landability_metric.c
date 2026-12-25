#include <stdio.h>
#include <stdlib.h>

// Function to calculate the landability metric
double calculate_landability_metric(int runnable, int backend_availability, int dependency_depth, double historical_land_rate) {
    return ((double)runnable * backend_availability * dependency_depth * historical_land_rate);
}

// Function to update the planner based on the landability metric
void update_planner(double current_runway, double current_runnable, int current_backend_availability, int current_dependency_depth, double current_historical_land_rate) {
    double new_runway = current_runway;
    double new_runnable = current_runnable;
    double landability_metric = calculate_landability_metric(new_runnable, current_backend_availability, current_dependency_depth, current_historical_land_rate);

    if (landability_metric > 6.45) {
        new_runway += 1892;
    } else {
        new_runway -= 7;
    }

    printf("Updated Runway: %.2f\n", new_runway);
    printf("Updated Runnable: %d\n", new_runnable);
}

int main() {
    // Example usage of the functions
    double current_runway = 6.45;
    int current_runnable = 1892;
    int current_backend_availability = 7;
    int current_dependency_depth = 2;
    double current_historical_land_rate = 0.95;

    update_planner(current_runway, current_runnable, current_backend_availability, current_dependency_depth, current_historical_land_rate);

    return 0;
}
