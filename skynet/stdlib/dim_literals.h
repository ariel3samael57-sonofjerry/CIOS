#ifndef SKYNET_DIM_LITERALS_H
#define SKYNET_DIM_LITERALS_H

/* dimensionally-aware numeric literals + test vectors */
typedef struct { double val; int dim; } dim_num;

dim_num dim_lit(double v, int d);

/* test_vectors: dim_lit(5.0,1) == 5m; dim_lit(2.0,2) == 2m^2 */

#endif
