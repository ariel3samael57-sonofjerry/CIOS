#include <stdio.h>
int main(void) {
  /* sensitivity sweep stub for paper */
  double sizes[] = {0.01, 0.02, 0.05};
  for (int i=0; i<3; i++) printf("%f\n", sizes[i]);
  return 0;
}
