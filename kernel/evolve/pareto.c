#include <stdbool.h>
#include <stdbool.h>

bool dominates(int *a, int *b, int m) {
    bool better = false;
    for (int i = 0; i < m; i++) {
        if (a[i] > b[i]) return false;
        if (a[i] < b[i]) better = true;
    }
    return better;
}

int pareto_rank(int *pop, int n, int m, int *rank) {
    for (int i = 0; i < n; i++) rank[i] = 0;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            if (i != j && dominates(&pop[i*m], &pop[j*m], m))
                rank[j]++;
    return 0;
}

#include <stddef.h>

struct fitness { double objs[4]; };

static struct fitness front[64];
static size_t front_sz;

bool pareto_update(const struct fitness *f) {
    for (size_t i = 0; i < front_sz; i++) {
        bool dom = true;
        for (int j = 0; j < 4; j++)
            if (f->objs[j] <= front[i].objs[j]) { dom = false; break; }
        if (dom) return false;
    }
    if (front_sz < 64) front[front_sz++] = *f;
    return true;
}
#include <kernel/evolve/pareto.h>
#include <kernel/mm/slab.h>
#include <kernel/util/string.h>

struct pareto_front {
    struct pareto_individual **individuals;
    size_t count;
    size_t capacity;
    size_t num_objectives;
};

struct pareto_individual {
    double *objectives;
    void *genome;
    size_t genome_size;
    int rank;
    double crowding_distance;
};

struct pareto_front *pareto_front_create(size_t num_objectives)
{
    struct pareto_front *front = kmalloc(sizeof(*front));
    if (!front)
        return NULL;

    front->individuals = kmalloc(16 * sizeof(*front->individuals));
    if (!front->individuals) {
        kfree(front);
        return NULL;
    }

    front->count = 0;
    front->capacity = 16;
    front->num_objectives = num_objectives;
    return front;
}

void pareto_front_destroy(struct pareto_front *front)
{
    if (!front)
        return;

    for (size_t i = 0; i < front->count; i++) {
        struct pareto_individual *ind = front->individuals[i];
        kfree(ind->objectives);
        kfree(ind->genome);
        kfree(ind);
    }
    kfree(front->individuals);
    kfree(front);
}

static int dominates(const double *a, const double *b, size_t n)
{
    int better = 0;
    for (size_t i = 0; i < n; i++) {
        if (a[i] > b[i])
            return 0;
        if (a[i] < b[i])
            better = 1;
    }
    return better;
}

static void ensure_capacity(struct pareto_front *front)
{
    if (front->count < front->capacity)
        return;

    size_t new_cap = front->capacity * 2;
    struct pareto_individual **new_arr = krealloc(front->individuals,
        new_cap * sizeof(*front->individuals));
    if (!new_arr)
        return;

    front->individuals = new_arr;
    front->capacity = new_cap;
}

int pareto_front_add(struct pareto_front *front, const double *objectives,
                     const void *genome, size_t genome_size)
{
    if (!front || !objectives || !genome)
        return -1;

    for (size_t i = 0; i < front->count; i++) {
        struct pareto_individual *existing = front->individuals[i];
        if (dominates(existing->objectives, objectives, front->num_objectives))
            return 0;
        if (dominates(objectives, existing->objectives, front->num_objectives)) {
            kfree(existing->objectives);
            kfree(existing->genome);
            front->individuals[i] = front->individuals[--front->count];
            i--;
        }
    }

    ensure_capacity(front);
    if (front->count >= front->capacity)
        return -1;

    struct pareto_individual *ind = kmalloc(sizeof(*ind));
    if (!ind)
        return -1;

    ind->objectives = kmalloc(front->num_objectives * sizeof(double));
    if (!ind->objectives) {
        kfree(ind);
        return -1;
    }

    ind->genome = kmalloc(genome_size);
    if (!ind->genome) {
        kfree(ind->objectives);
        kfree(ind);
        return -1;
    }

    memcpy(ind->objectives, objectives, front->num_objectives * sizeof(double));
    memcpy(ind->genome, genome, genome_size);
    ind->genome_size = genome_size;
    ind->rank = 0;
    ind->crowding_distance = 0.0;

    front->individuals[front->count++] = ind;
    return 1;
}

static int compare_objective(const void *a, const void *b, void *ctx)
{
    size_t obj_idx = *(size_t *)ctx;
    const struct pareto_individual *ia = *(const struct pareto_individual **)a;
    const struct pareto_individual *ib = *(const struct pareto_individual **)b;
    double diff = ia->objectives[obj_idx] - ib->objectives[obj_idx];
    return (diff > 0) - (diff < 0);
}

void pareto_front_compute_crowding(struct pareto_front *front)
{
    if (!front || front->count <= 2)
        return;

    for (size_t i = 0; i < front->count; i++)
        front->individuals[i]->crowding_distance = 0.0;

    for (size_t m = 0; m < front->num_objectives; m++) {
        qsort_r(front->individuals, front->count, sizeof(*front->individuals),
                compare_objective, &m);

        front->individuals[0]->crowding_distance = 1.0 / 0.0;
        front->individuals[front->count - 1]->crowding_distance = 1.0 / 0.0;

        double min_val = front->individuals[0]->objectives[m];
        double max_val = front->individuals[front->count - 1]->objectives[m];
        double range = max_val - min_val;

        if (range == 0.0)
            continue;

        for (size_t i = 1; i < front->count - 1; i++) {
            double prev = front->individuals[i - 1]->objectives[m];
            double next = front->individuals[i + 1]->objectives[m];
            front->individuals[i]->crowding_distance += (next - prev) / range;
        }
    }
}

size_t pareto_front_select(struct pareto_front *front,
                           struct pareto_individual **out, size_t n)
{
    if (!front || !out || n == 0)
        return 0;

    pareto_front_compute_crowding(front);

    qsort_r(front->individuals, front->count, sizeof(*front->individuals),
            [](const void *a, const void *b, void *ctx) {
                (void)ctx;
                const struct pareto_individual *ia = *(const struct pareto_individual **)a;
                const struct pareto_individual *ib = *(const struct pareto_individual **)b;
                if (ia->rank != ib->rank)
                    return ia->rank - ib->rank;
                return (ib->crowding_distance > ia->crowding_distance) -
                       (ib->crowding_distance < ia->crowding_distance);
            }, NULL);

    size_t to_copy = front->count < n ? front->count : n;
    for (size_t i = 0; i < to_copy; i++)
        out[i] = front->individuals[i];

    return to_copy;
}

size_t pareto_front_count(const struct pareto_front *front)
{
    return front ? front->count : 0;
}

const double *pareto_front_objectives(const struct pareto_individual *ind)
{
    return ind ? ind->objectives : NULL;
}

const void *pareto_front_genome(const struct pareto_individual *ind, size_t *size)
{
    if (!ind)
        return NULL;
    if (size)
        *size = ind->genome_size;
    return ind->genome;
}
