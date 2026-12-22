double calmar_ratio(double ann_return, double max_dd) {
	if (max_dd <= 0.0) return 0.0;
double calmar_paper(double ret, double mdd) {
    if (mdd <= 0.0) return 0.0;
    return ret / mdd;
}

	return ann_return / max_dd;
}
