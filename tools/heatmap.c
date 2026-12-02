#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/**
 * generate_heatmap_html - Produce an HTML heatmap from a correlation matrix.
 * @corr: Pointer to a square matrix of size n*n stored row‑major.
 * @n:    Dimension of the matrix (number of indicators).
 * @filename: Path to the output HTML file.
 *
 * The function creates a simple HTML table where each cell background
 * colour reflects the correlation value: blue for -1.0, white for 0.0,
 * red for +1.0.  The colour is computed by linear interpolation.
 *
 * Returns 0 on success, non‑zero on failure.
 */
int generate_heatmap_html(const float *corr, size_t n, const char *filename)
{
    FILE *fp = fopen(filename, "w");
    if (!fp) {
        return -1;
    }

    const char *header =
        "<!DOCTYPE html>\n"
        "<html lang=\"en\"><head><meta charset=\"UTF-8\"><title>Correlation Heatmap</title>"
        "<style>table{border-collapse:collapse;}td{width:30px;height:30px;text-align:center;}"
        "</style></head><body><h2>Indicator Correlation Heatmap</h2><table>\n";
    fputs(header, fp);

    for (size_t i = 0; i < n; ++i) {
        fputs("<tr>", fp);
        for (size_t j = 0; j < n; ++j) {
            float v = corr[i * n + j];
            if (v < -1.0f) v = -1.0f;
            if (v >  1.0f) v =  1.0f;

            int r, g, b;
            if (v < 0.0f) {
                r = (int)((v + 1.0f) * 255);
                g = (int)((v + 1.0f) * 255);
                b = 255;
            } else {
                r = 255;
                g = (int)((1.0f - v) * 255);
                b = (int)((1.0f - v) * 255);
            }

            char style[64];
            snprintf(style, sizeof(style),
                     "background-color:rgb(%d,%d,%d);", r, g, b);

            char cell[128];
            snprintf(cell, sizeof(cell),
                     "<td style=\"%s\">%.2f</td>", style, v);
            fputs(cell, fp);
        }
        fputs("</tr>\n", fp);
    }

    const char *footer = "</table></body></html>\n";
    fputs(footer, fp);
    fclose(fp);
    return 0;
}
