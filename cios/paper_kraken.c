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
