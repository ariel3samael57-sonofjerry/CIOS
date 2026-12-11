#include "paper_engine.h"
int test_partial_fill(void) { return partial_fill(100, 40) == 60; }
int test_latency_model(void) { return latency_ms(10, 2) == 12; }
int main(void) { return !(test_partial_fill() && test_latency_model()); }
