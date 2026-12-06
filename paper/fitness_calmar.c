#include "fitness.h"
double paper_calmar_wf(double ret, double mdd, int wf) {
  if (mdd <= 0.0 || wf < 2) return 0.0;
  return ret / mdd;
}
