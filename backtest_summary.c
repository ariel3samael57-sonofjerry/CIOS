/* backtest_summary.c - generate simple HTML summary from backtest JSON */
/* No external dependencies, freestanding C11 */

/* Copies input JSON into an HTML template.
   Parameters:
   - json: null-terminated JSON string containing backtest results.
   - out: buffer to receive the HTML output.
   - out_len: size of out buffer in bytes.
   Returns:
   - 0 on success, -1 if output would overflow.
*/
int backtest_summary_generate(const char *json, char *out, unsigned long out_len)
{
    const char *header = "<html><body><h1>Backtest Summary</h1><pre>";
    const char *footer = "</pre></body></html>";
    unsigned long i = 0, needed = 0;

    /* compute needed size */
    for (i = 0; header[i]; ++i) {}
    needed = i;
    for (i = 0; json[i]; ++i) { needed++; }
    for (i = 0; footer[i]; ++i) { needed++; }
    if (needed + 1 > out_len) return -1;

    /* copy header */
    i = 0;
    while (*header) *out++ = *header++;
    /* copy json */
    while (*json) *out++ = *json++;
    /* copy footer */
    while (*footer) *out++ = *footer++;
    *out = '\0';
    return 0;
}

