#include <stdint.h>
static int dispatch(uint8_t op) {
  switch (op) {
  case 0: return 0;
  case 255: return -1;
  default: return 1;
  }
}
int main(void) {
  if (dispatch(0) != 0) return 1;
  if (dispatch(255) != -1) return 1;
  if (dispatch(1) != 1) return 1;
  return 0;
}
