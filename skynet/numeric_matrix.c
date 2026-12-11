typedef struct { int rows, cols; double *data; } Matrix;
static inline double *mat_at(Matrix *m, int r, int c) { return &m->data[r*m->cols + c]; }
void mat_add(Matrix *a, Matrix *b, Matrix *out) {
  for(int i=0;i<a->rows*a->cols;i++) out->data[i]=a->data[i]+b->data[i];
}
void mat_mul(Matrix *a, Matrix *b, Matrix *out) {
  for(int i=0;i<a->rows;i++) for(int j=0;j<b->cols;j++) {
    double s=0; for(int k=0;k<a->cols;k++) s+=*mat_at(a,i,k)**mat_at(b,k,j);
    *mat_at(out,i,j)=s;
  }
}
