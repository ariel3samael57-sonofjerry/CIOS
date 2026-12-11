typedef struct { int min, max, v; } RangeInt;
static inline RangeInt ri_new(int min, int max, int init) {
  RangeInt r = {min, max, init<min?min:init>max?max:init}; return r;
}
static inline RangeInt ri_add(RangeInt a, int d) {
  long nv = (long)a.v + d; if (nv < a.min) nv = a.min; if (nv > a.max) nv = a.max;
  a.v = (int)nv; return a;
}
// PID example stub using range-checked type (paper only)
