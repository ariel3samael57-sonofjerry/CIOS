#include <stdint.h>
enum signal { NONE=0, BUY=1, SELL=2 };
enum signal ma_cross(uint32_t fast, uint32_t slow) { return fast>slow ? BUY : SELL; }
enum signal rsi(uint32_t v) { return v>70 ? SELL : (v<30 ? BUY : NONE); }
