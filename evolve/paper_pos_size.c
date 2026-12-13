#include <stdint.h>
double cios_paper_grid_pos_size(double min_r, double max_r, double step, double (*fit)(double)) {
  double best_r = min_r, best_f = -1.0;
  for (double r = min_r; r <= max_r; r += step) {
    double f = fit(r);
    if (f > best_f) { best_f = f; best_r = r; }
  }
  return best_r;
}
