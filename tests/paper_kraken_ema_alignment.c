#include <stdbool.h>
static bool ema_align(int tf1, int tf2) { return tf1 > 0 && tf2 > tf1; }
int main(void) {
  if (!ema_align(5, 10)) return 1;
  return 0;
}
