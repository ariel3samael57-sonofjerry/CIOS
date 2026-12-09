#include <stdbool.h>

bool fee_aware_entry(double expected_edge, double roundtrip_fee, double margin) {
    if (roundtrip_fee <= 0.0) return false;
    return expected_edge > roundtrip_fee * (1.0 + margin);
}
