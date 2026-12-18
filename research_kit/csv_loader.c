/* CSV dataset loader stub for AI language research kit */

/* Load a CSV dataset from the given file path.
 * Parameters:
 *   path    - null‑terminated string with the file location
 *   out_data- pointer that will receive allocated dataset pointer (unused)
 *   out_len - pointer that will receive number of records (unused)
 * Returns:
 *   0 on success, negative error code on failure.
 *
 * This is a stub implementation; it always returns -1 to indicate
 * that CSV loading is not yet supported on the testnet.
 */
int csv_load_dataset(const char *path, void **out_data, unsigned *out_len)
{
    (void)path;
    (void)out_data;
    (void)out_len;
    return -1;
}
