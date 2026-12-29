#include "alert.h"
static struct { entity_t e; cause_t c; state_t s; } last;
void dedup_alert(entity_t e, cause_t c, state_t s, bool crit) {
  if (crit || e != last.e || c != last.c || s != last.s) {
    last.e = e; last.c = c; last.s = s;
    emit_alert(e, c, s);
    if (!crit) log_digest(e, c);
  }
}
