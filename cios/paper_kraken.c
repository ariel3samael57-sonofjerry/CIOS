#include <stdint.h>

/* paper-only multi-asset heat: sum |pos|*vol scaled by 1e-4 */
uint32_t paper_kraken_heat(const int64_t *pos, const uint32_t *vol, size_t n) {
    uint64_t h = 0;
    for (size_t i = 0; i < n; i++) {
        uint64_t a = (pos[i] < 0) ? (uint64_t)-pos[i] : (uint64_t)pos[i];
        h += a * vol[i];
    }
    return (uint32_t)(h / 10000);
}
#include "backtest.h"

int walkforward_15m_btc(const frame_t *frames, size_t n) {
    if (!frames || n == 0) return -1;
    for (size_t i = 0; i + 96 < n; i += 48) {
        optimize_window(frames + i, 96);
        validate_oos(frames + i + 96, 48);
    }
    return 0;
}
#include <stdint.h>
static int32_t synth_pairs[4] = {100, 105, 98, 110};
int sector_rotation(void) {
    int32_t sum = 0;
    for (int i = 0; i < 4; i++) sum += synth_pairs[i];
    return sum / 4;
}
void paper_kraken_weekly(void) {
 int top = select_top_paper_evolve();
 char *s = cios_model_call("gemini","weekly paper summary for evolve "+top);
 if (!s) s = cios_model_call("groq", "weekly paper summary for evolve "+top);
 if (!s) s = cios_model_call("openrouter", "weekly paper summary for evolve "+top);
 if (!s) s = cios_model_call("local", "weekly paper summary for evolve "+top);
 emit_text_report(s);
}
// paper kraken risk parity (freestanding C11)
static void risk_parity(double *w, const double *v, int n) {
    double s = 0.0;
    for (int i = 0; i < n; i++) { w[i] = 1.0 / v[i]; s += w[i]; }
    for (int i = 0; i < n; i++) w[i] /= s;
}

double kraken_fee_impact(uint32_t runs, double fee, double vol) {
	double sum = 0.0;
	for (uint32_t i = 0; i < runs; i++) {
		double ret = (mc_next() - 0.5) * 2.0 * vol;
		double after = 1.0 + ret - fee;
		if (after < 0.0) after = 0.0;
		sum += after;
	}
	return sum / runs;
}
