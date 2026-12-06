#include "fitness.h"

void mtf_aggregate_paper(int tf[], int n) {
    for (int i = 0; i < n; i++) {
        fitness_hook(tf[i]);
    }
}
