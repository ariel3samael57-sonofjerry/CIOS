/* Minimal vector type with dimensional annotation for SEAL kernel */
#ifndef SEAL_VECTOR_H
#define SEAL_VECTOR_H

/* Annotation macro for compile‑time dimension (optional) */
#define VECTOR_DIM(N) ((size_t)(N))

/* A generic n‑dimensional vector. The actual storage follows the struct.
 * Users must ensure that enough memory is provided for `dim` elements. */
typedef struct {
    size_t dim;   /* Number of elements */
    float data[]; /* Flexible array member holding the components */
} vector_t;

/* Helper to compute the size in bytes needed for a vector of dimension `d`. */
static inline size_t vector_size_bytes(size_t d)
{
    return sizeof(vector_t) + d * sizeof(float);
}

#endif /* SEAL_VECTOR_H */

