/* CSV dataset loader stub for experiment tooling (ENGRES) */
/* This implementation is a placeholder for freestanding environments. */
/* It provides a minimal API that can be expanded later. */

/* Define a simple structure to hold CSV data in memory.
 * In a real implementation this would be populated by parsing.
 */
typedef struct {
    const char *data;   /* Pointer to raw CSV bytes */
    unsigned long size; /* Size of data in bytes */
} csv_dataset_t;

/* Load CSV data from a memory buffer.
 * Parameters:
 *   src   - pointer to CSV data buffer
 *   len   - length of the buffer
 *   out   - pointer to csv_dataset_t to receive the dataset
 * Returns 0 on success, non-zero on error.
 * This stub simply stores the pointer and length without validation.
 */
static inline int csv_load_from_memory(const char *src, unsigned long len, csv_dataset_t *out) {
    if (!src || !out) {
        return -1;
    }
    out->data = src;
    out->size = len;
    return 0;
}
#include <stddef.h>

int csv_load(const char *path, void *buf, size_t len) {
    (void)path; (void)buf; (void)len;
    return 0;
}
