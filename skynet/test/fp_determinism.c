// Skynet FP determinism vectors (paper only)
static int fp_det(void) {
  volatile double x = 1.0;
  volatile double y = 2.0;
  volatile double z = x + y;
  return (z == 3.0) ? 1 : 0;
}
