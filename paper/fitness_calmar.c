#include "fitness.h"

double paper_calmar_wf(double ret, double mdd, int wf) {
  if (mdd <= 0.0 || wf < 2) return 0.0;
  return ret / mdd;
}

double paper_fitness_calmar(double ret, double mdd) {
	if (mdd <= 0.0) return 0.0;
	return ret / mdd;
}
