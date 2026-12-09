#include <stdint.h>
enum class { SPEC=0, INFRA=1, CAP=2, FALSE=3, TRANS=4 };
static const uint8_t route[5] = {0,1,2,0,1};
uint8_t triage(uint32_t id, uint8_t kind) {
  if (kind == 1) return route[SPEC];
  if ((id & 3) == 0) return route[INFRA];
  if (kind > 2) return route[CAP];
  return route[TRANS];
}
