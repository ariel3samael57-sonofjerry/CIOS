/* 
 * backtest_kraken.c
 * 
 * Implements a walk-forward backtest harness for Kraken historical data.
 * This file is intended for paper-only backtesting; no live orders or API keys.
 * The function walk_forward_backtest() takes a path to a CSV file containing
 * historical OHLCV data, a training window size, and a step size. It iterates
 * over the data, training on each window and evaluating on the subsequent
 * window. The function returns the number of completed walk-forward steps.
 * 
 * Note: This is a minimal placeholder implementation. Real strategy logic
 * should be inserted where indicated.
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Simple struct to hold OHLCV data for a single bar */
typedef struct {
    double timestamp;
    double open;
    double high;
    double low;
    double close;
    double volume;
} ohlcv_t;

/* Reads CSV data into a dynamically allocated array.
 * Returns the number of bars read via out_count. Caller must free the array. */
static int read_ohlcv_csv(const char *path, ohlcv_t **out_data, size_t *out_count) {
    FILE *fp = fopen(path, "r");
    if (!fp) return -1;
    /* Skip header */
    char line[1024];
    if (!fgets(line, sizeof(line), fp)) { fclose(fp); return -1; }
    size_t capacity = 1024;
    ohlcv_t *data = malloc(capacity * sizeof(ohlcv_t));
    if (!data) { fclose(fp); return -1; }
    size_t count = 0;
    while (fgets(line, sizeof(line), fp)) {
        if (count >= capacity) {
            capacity *= 2;
            ohlcv_t *tmp = realloc(data, capacity * sizeof(ohlcv_t));
            if (!tmp) { free(data); fclose(fp); return -1; }
            data = tmp;
        }
        /* Expected CSV format: timestamp,open,high,low,close,volume */
        double ts, o, h, l, c, v;
        if (sscanf(line, "%lf,%lf,%lf,%lf,%lf,%lf", &ts, &o, &h, &l, &c, &v) == 6) {
            data[count].timestamp = ts;
            data[count].open = o;
            data[count].high = h;
            data[count].low = l;
            data[count].close = c;
            data[count].volume = v;
