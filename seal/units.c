typedef struct { int dim; } unit_t;
int check_dim(unit_t a, unit_t b) { return a.dim == b.dim; }
