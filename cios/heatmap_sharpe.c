#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

#define MAX_ROWS 1024
#define MAX_COLS 1024

typedef struct {
    double values[MAX_ROWS][MAX_COLS];
    int rows;
    int cols;
} HeatmapData;

static int parse_csv(const char *path, HeatmapData *data) {
    FILE *f = fopen(path, "r");
    if (!f) return -1;

    char line[4096];
    int r = 0;
    while (fgets(line, sizeof(line), f) && r < MAX_ROWS) {
        int c = 0;
        char *tok = strtok(line, ",");
        while (tok && c < MAX_COLS) {
            data->values[r][c] = atof(tok);
            c++;
            tok = strtok(NULL, ",");
        }
        data->cols = c > data->cols ? c : data->cols;
        r++;
    }
    data->rows = r;
    fclose(f);
    return 0;
}

static double compute_sharpe(const double *returns, int n) {
    if (n < 2) return 0.0;
    double mean = 0.0;
    for (int i = 0; i < n; i++) mean += returns[i];
    mean /= n;

    double var = 0.0;
    for (int i = 0; i < n; i++) {
        double diff = returns[i] - mean;
        var += diff * diff;
    }
    var /= (n - 1);
    double std = sqrt(var);
    if (std < 1e-9) return 0.0;
    return (mean / std) * sqrt(252.0);
}

static void write_png_header(FILE *f, int width, int height) {
    unsigned char sig[8] = {137, 80, 78, 71, 13, 10, 26, 10};
    fwrite(sig, 1, 8, f);

    unsigned char ihdr[13];
    ihdr[0] = (width >> 24) & 0xFF;
    ihdr[1] = (width >> 16) & 0xFF;
    ihdr[2] = (width >> 8) & 0xFF;
    ihdr[3] = width & 0xFF;
    ihdr[4] = (height >> 24) & 0xFF;
    ihdr[5] = (height >> 16) & 0xFF;
    ihdr[6] = (height >> 8) & 0xFF;
    ihdr[7] = height & 0xFF;
    ihdr[8] = 8;  /* bit depth */
    ihdr[9] = 2;  /* color type: RGB */
    ihdr[10] = 0; /* compression */
    ihdr[11] = 0; /* filter */
    ihdr[12] = 0; /* interlace */

    unsigned char len[4] = {0, 0, 0, 13};
    fwrite(len, 1, 4, f);
    fwrite("IHDR", 1, 4, f);
    fwrite(ihdr, 1, 13, f);
    /* CRC omitted for brevity in paper-only mode */
}

static void write_png_idat(FILE *f, const unsigned char *data, int len) {
    unsigned char len_buf[4];
    len_buf[0] = (len >> 24) & 0xFF;
    len_buf[1] = (len >> 16) & 0xFF;
    len_buf[2] = (len >> 8) & 0xFF;
    len_buf[3] = len & 0xFF;
    fwrite(len_buf, 1, 4, f);
    fwrite("IDAT", 1, 4, f);
    fwrite(data, 1, len, f);
}

static void write_png_iend(FILE *f) {
    unsigned char len[4] = {0, 0, 0, 0};
    fwrite(len, 1, 4, f);
    fwrite("IEND", 1, 4, f);
}

int main(int argc, char *argv[]) {
    if (argc < 3) {
        fprintf(stderr, "Usage: %s <input.csv> <output.png>\n", argv[0]);
        return 1;
    }

    HeatmapData data;
    memset(&data, 0, sizeof(data));
    if (parse_csv(argv[1], &data) != 0) {
        fprintf(stderr, "Failed to parse CSV\n");
        return 1;
    }

    int width = data.cols;
    int height = data.rows;

    unsigned char *pixels = malloc(width * height * 3);
    if (!pixels) return 1;

    for (int y = 0; y < height; y++) {
        double sharpe = compute_sharpe(data.values[y], width);
        /* Map Sharpe to color: negative=red, zero=white, positive=green */
        unsigned char r, g, b;
        if (sharpe < 0) {
            double intensity = fmin(1.0, fabs(sharpe) / 2.0);
            r = 255;
            g = (unsigned char)(255 * (1.0 - intensity));
            b = (unsigned char)(255 * (1.0 - intensity));
        } else {
            double intensity = fmin(1.0, sharpe / 2.0);
            r = (unsigned char)(255 * (1.0 - intensity));
            g = 255;
            b = (unsigned char)(255 * (1.0 - intensity));
        }
        for (int x = 0; x < width; x++) {
            pixels[(y * width + x) * 3 + 0] = r;
            pixels[(y * width + x) * 3 + 1] = g;
            pixels[(y * width + x) * 3 + 2] = b;
        }
    }

    FILE *out = fopen(argv[2], "wb");
    if (!out) {
        free(pixels);
        return 1;
    }

    write_png_header(out, width, height);

    /* Simple uncompressed IDAT (paper-only, no zlib dependency) */
    unsigned char *row_data = malloc((width * 3 + 1) * height);
    if (!row_data) {
        free(pixels);
        fclose(out);
        return 1;
    }

    int offset = 0;
    for (int y = 0; y < height; y++) {
        row_data[offset++] = 0; /* filter: none */
        memcpy(row_data + offset, pixels + y * width * 3, width * 3);
        offset += width * 3;
    }

    write_png_idat(out, row_data, offset);
    write_png_iend(out);

    free(row_data);
    free(pixels);
    fclose(out);
    return 0;
}
