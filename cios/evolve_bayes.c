#include <stdint.h>
int32_t evolve_bayes_paper(int32_t scores[4]) {
  int32_t mu = 0;
  for (int i = 0; i < 4; i++) mu += scores[i];
  mu /= 4;
  if (mu < 0) mu = 0;
  return mu;
}
