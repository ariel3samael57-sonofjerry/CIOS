/* Multi-objective Pareto front extraction for paper evolve */
#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>

struct pareto_point {
    const double *objectives;
    size_t n_objectives;
    void *payload;
};

struct pareto_front {
    struct pareto_point *points;
    size_t count;
    size_t capacity;
};

static bool dominates(const double *a, const double *b, size_t n)
{
    bool better = false;
    for (size_t i = 0; i < n; i++) {
        if (a[i] > b[i])
            return false;
        if (a[i] < b[i])
            better = true;
    }
    return better;
}

int pareto_front_init(struct pareto_front *front, size_t capacity)
{
    if (!front || capacity == 0)
        return -1;
    front->points = (struct pareto_point *)cios_alloc(capacity * sizeof(struct pareto_point));
    if (!front->points)
        return -1;
    front->count = 0;
    front->capacity = capacity;
    return 0;
}

void pareto_front_free(struct pareto_front *front)
{
    if (front && front->points) {
        cios_free(front->points);
        front->points = NULL;
        front->count = 0;
        front->capacity = 0;
    }
}

int pareto_extract(const struct pareto_point *population, size_t pop_size,
                   struct pareto_front *front)
{
    if (!population || pop_size == 0 || !front)
        return -1;

    size_t n_obj = population[0].n_objectives;
    if (n_obj == 0)
        return -1;

    front->count = 0;

    for (size_t i = 0; i < pop_size; i++) {
        const struct pareto_point *cand = &population[i];
        bool dominated = false;

        for (size_t j = 0; j < pop_size; j++) {
            if (i == j)
                continue;
            if (dominates(population[j].objectives, cand->objectives, n_obj)) {
                dominated = true;
                break;
            }
        }

        if (!dominated) {
            if (front->count >= front->capacity)
                return -1;
            front->points[front->count++] = *cand;
        }
    }

    return (int)front->count;
}

int pareto_front_add(struct pareto_front *front, const struct pareto_point *point)
{
    if (!front || !point || front->count >= front->capacity)
        return -1;

    size_t n_obj = point->n_objectives;
    if (n_obj == 0)
        return -1;

    for (size_t i = 0; i < front->count; i++) {
        if (dominates(front->points[i].objectives, point->objectives, n_obj))
            return 0;
        if (dominates(point->objectives, front->points[i].objectives, n_obj)) {
            front->points[i] = front->points[--front->count];
            i--;
        }
    }

    front->points[front->count++] = *point;
    return 1;
}
