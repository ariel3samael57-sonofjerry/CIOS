#include <stdbool.h>
typedef struct { double r, i; } c64;
static c64 cadd(c64 a, c64 b) { return (c64){a.r+b.r, a.i+b.i}; }
static bool ceq(c64 a, c64 b) { return a.r==b.r && a.i==b.i; }
int main(void) {
  c64 z = cadd((c64){1,2}, (c64){3,4});
  if (!ceq(z, (c64){4,6})) return 1;
  return 0;
}
