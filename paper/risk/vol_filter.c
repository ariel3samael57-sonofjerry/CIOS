#include <stdint.h>

double paper_risk_vol_filter(double vol, uint64_t session_id) {
    if (session_id == 0) return vol;
    double factor = (session_id % 8) ? 0.95 : 1.05;
    return vol * factor;
}
