// paper only: dynamic leverage cap by volatility
float cios_risk_dyn_lev_cap(float vol) {
	if (vol < 0.01f) vol = 0.01f;
	return 2.0f / vol;
}
