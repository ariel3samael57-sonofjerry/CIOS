#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    double equity;
    int step;
} EquityPoint;

int generate_equity_curve(const EquityPoint *points, int count, const char *filename) {
    if (!points || count <= 0 || !filename) return -1;

    FILE *f = fopen(filename, "w");
    if (!f) return -1;

    fprintf(f, "svg width=\"800\" height=\"400\" xmlns=\"http://www.w3.org/2000/svg\">\n");
    fprintf(f, "rect width=\"100%%\" height=\"100%%\" fill=\"white\"/>\n");

    double min_eq = points[0].equity;
    double max_eq = points[0].equity;
    for (int i = 1; i < count; i++) {
        if (points[i].equity < min_eq) min_eq = points[i].equity;
        if (points[i].equity > max_eq) max_eq = points[i].equity;
    }

    double range = max_eq - min_eq;
    if (range == 0) range = 1.0;

    fprintf(f, "polyline points=\"");
    for (int i = 0; i < count; i++) {
        double x = (double)i / (count - 1) * 780 + 10;
        double y = 390 - ((points[i].equity - min_eq) / range) * 380;
        fprintf(f, "%.2f,%.2f ", x, y);
    }
    fprintf(f, "\" fill=\"none\" stroke=\"blue\" stroke-width=\"2\"/>\n");

    fprintf(f, "</svg>\n");
    fclose(f);
    return 0;
}

int main(void) {
    EquityPoint pts[] = {{100.0, 0}, {110.0, 1}, {105.0, 2}, {120.0, 3}};
    int ret = generate_equity_curve(pts, 4, "equity.svg");
    return ret;
}
