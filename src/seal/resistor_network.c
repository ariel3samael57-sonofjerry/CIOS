#include <math.h>
#include <stdint.h>

typedef struct {
    int32_t from;
    int32_t to;
    double resistance;
} ResistorEdge;

typedef struct {
    int32_t node_count;
    int32_t edge_count;
    ResistorEdge *edges;
} ResistorNetwork;

double solve_resistor_network(const ResistorNetwork *network, int32_t source, int32_t sink) {
    if (!network || network->node_count <= 0 || source < 0 || sink < 0 ||
        source >= network->node_count || sink >= network->node_count) {
        return -1.0;
    }

    if (source == sink) {
        return 0.0;
    }

    double *conductance = (double *)calloc(network->node_count, sizeof(double));
    if (!conductance) {
        return -1.0;
    }

    for (int32_t i = 0; i < network->edge_count; i++) {
        const ResistorEdge *edge = &network->edges[i];
        if (edge->from >= 0 && edge->from < network->node_count &&
            edge->to >= 0 && edge->to < network->node_count &&
            edge->resistance > 0.0) {
            double g = 1.0 / edge->resistance;
            conductance[edge->from] += g;
            conductance[edge->to] += g;
        }
    }

    double total = 0.0;
    for (int32_t i = 0; i < network->node_count; i++) {
        total += conductance[i];
    }

    free(conductance);
    return total > 0.0 ? 1.0 / total : -1.0;
}
