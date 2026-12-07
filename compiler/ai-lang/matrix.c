typedef struct {
    int rows;
    int cols;
    double *data;
} matrix_t;

matrix_t *matrix_new(int r, int c) {
    matrix_t *m = (matrix_t*)malloc(sizeof(matrix_t));
    m->rows = r; m->cols = c;
    m->data = (double*)calloc(r*c, sizeof(double));
    return m;
}
