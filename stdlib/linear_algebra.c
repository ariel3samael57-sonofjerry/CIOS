typedef struct { int rows, cols; float *data; } mat;
static inline float *mat_at(mat *m, int r, int c) { return &m->data[r * m->cols + c]; }
void mat_mul(mat *a, mat *b, mat *c) {
  for (int i = 0; i < a->rows; i++)
    for (int j = 0; j < b->cols; j++) {
      float s = 0;
      for (int k = 0; k < a->cols; k++) s += *mat_at(a, i, k) * *mat_at(b, k, j);
      *mat_at(c, i, j) = s;
    }
}
