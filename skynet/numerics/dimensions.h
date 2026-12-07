/* skynet numerics: dimensional analysis types (C11) */
typedef struct { double v; } dim_length;
typedef struct { double v; } dim_time;
typedef struct { double v; } dim_mass;
static inline dim_length dim_add_l(dim_length a, dim_length b) { dim_length r = {a.v + b.v}; return r; }
static inline dim_time dim_add_t(dim_time a, dim_time b) { dim_time r = {a.v + b.v}; return r; }
