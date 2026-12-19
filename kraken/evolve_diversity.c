#include <stddef.h>
#include <stdint.h>
#include <math.h>

double kraken_diversity_term(const double *population, size_t pop_size,
                             size_t genome_len, double *out_grad)
{
    if (!population || pop_size < 2 || genome_len == 0) {
        return 0.0;
    }

    double sum = 0.0;
    double *centroid = (double *)alloca(genome_len * sizeof(double));
    for (size_t g = 0; g < genome_len; g++) {
        centroid[g] = 0.0;
    }

    for (size_t i = 0; i < pop_size; i++) {
        const double *ind = population + i * genome_len;
        for (size_t g = 0; g < genome_len; g++) {
            centroid[g] += ind[g];
        }
    }
    for (size_t g = 0; g < genome_len; g++) {
        centroid[g] /= (double)pop_size;
    }

    for (size_t i = 0; i < pop_size; i++) {
        const double *ind = population + i * genome_len;
        double dist2 = 0.0;
        for (size_t g = 0; g < genome_len; g++) {
            double diff = ind[g] - centroid[g];
            dist2 += diff * diff;
            if (out_grad) {
                out_grad[i * genome_len + g] = 2.0 * diff / (double)pop_size;
            }
        }
        sum += sqrt(dist2 + 1e-12);
    }

    return sum / (double)pop_size;
}
