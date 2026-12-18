#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint32_t row;
    uint32_t col;
    double val;
} engres_entry_t;

typedef struct {
    uint32_t rows;
    uint32_t cols;
    uint32_t nnz;
    uint32_t cap;
    engres_entry_t *entries;
} engres_sparse_t;

int engres_sparse_init(engres_sparse_t *m, uint32_t rows, uint32_t cols, uint32_t cap) {
    if (!m || rows == 0 || cols == 0 || cap == 0) return -1;
    m->rows = rows;
    m->cols = cols;
    m->nnz = 0;
    m->cap = cap;
    m->entries = (engres_entry_t *)0;
    return 0;
}

int engres_sparse_insert(engres_sparse_t *m, uint32_t r, uint32_t c, double v) {
    if (!m || r >= m->rows || c >= m->cols) return -1;
    if (m->nnz >= m->cap) return -2;
    for (uint32_t i = 0; i < m->nnz; i++) {
        if (m->entries[i].row == r && m->entries[i].col == c) {
            m->entries[i].val = v;
            return 0;
        }
    }
    m->entries[m->nnz].row = r;
    m->entries[m->nnz].col = c;
    m->entries[m->nnz].val = v;
    m->nnz++;
    return 0;
}

double engres_sparse_get(const engres_sparse_t *m, uint32_t r, uint32_t c) {
    if (!m || r >= m->rows || c >= m->cols) return 0.0;
    for (uint32_t i = 0; i < m->nnz; i++) {
        if (m->entries[i].row == r && m->entries[i].col == c) {
            return m->entries[i].val;
        }
    }
    return 0.0;
}

void engres_sparse_free(engres_sparse_t *m) {
    if (!m) return;
    m->entries = (engres_entry_t *)0;
    m->nnz = 0;
    m->cap = 0;
    m->rows = 0;
    m->cols = 0;
}

uint32_t engres_sparse_count(const engres_sparse_t *m) {
    if (!m) return 0;
    return m->nnz;
}
