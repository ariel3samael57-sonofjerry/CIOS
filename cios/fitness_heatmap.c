#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    double x;
    double y;
    double fitness;
} Point;

int render_heatmap(const Point *pts, int n, int grid_w, int grid_h, FILE *out) {
    if (!pts || n <= 0 || grid_w <= 0 || grid_h <= 0 || !out) return -1;

    double min_x = pts[0].x, max_x = pts[0].x;
    double min_y = pts[0].y, max_y = pts[0].y;
    for (int i = 1; i < n; i++) {
        if (pts[i].x < min_x) min_x = pts[i].x;
        if (pts[i].x > max_x) max_x = pts[i].x;
        if (pts[i].y < min_y) min_y = pts[i].y;
        if (pts[i].y > max_y) max_y = pts[i].y;
    }

    double dx = (max_x - min_x) / (double)grid_w;
    double dy = (max_y - min_y) / (double)grid_h;

    for (int gy = grid_h - 1; gy >= 0; gy--) {
        for (int gx = 0; gx < grid_w; gx++) {
            double cx = min_x + (gx + 0.5) * dx;
            double cy = min_y + (gy + 0.5) * dy;
            double best = -1e18;
            for (int i = 0; i < n; i++) {
                double ddx = pts[i].x - cx;
                double ddy = pts[i].y - cy;
                double dist2 = ddx * ddx + ddy * ddy;
                if (dist2 < 1e-12 && pts[i].fitness > best) {
                    best = pts[i].fitness;
                }
            }
            if (best > -1e17) {
                fprintf(out, "%.2f ", best);
            } else {
                fprintf(out, "     ");
            }
        }
        fprintf(out, "\n");
    }
    return 0;
}
