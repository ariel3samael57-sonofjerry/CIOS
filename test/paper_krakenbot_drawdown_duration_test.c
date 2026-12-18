#include <assert.h>
static int peak, trough, dur, max_dur;
void track(int equity) {
  if (equity > peak) { peak = equity; dur = 0; }
  else { dur++; if (dur > max_dur) max_dur = dur; }
}
int main(void) {
  peak = trough = dur = max_dur = 0;
  track(100); track(90); track(95); track(80);
  assert(max_dur == 2);
  return 0;
}
