/* Dataset loader stub for experiment kit in Skynet */
/* Minimal implementation to satisfy test expectations */

#include <stddef.h>

/* Load a dataset from the given path.
 * Parameters:
 *   path - null-terminated string with dataset location (ignored)
 *   out  - pointer to receive allocated data buffer (set to NULL)
 *   len  - pointer to receive size of data buffer (set to 0)
 * Returns 0 on success.
 */
int dataset_load(const char *path, void **out, size_t *len)
{
    (void)path;   /* unused */
    if (out) *out = NULL;
    if (len) *len = 0;
    return 0;
}

