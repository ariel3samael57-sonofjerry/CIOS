static const struct {
	double vol;
	double target_risk;
	double expected_pos;
} vol_vectors[] = {
	{0.10, 0.02, 0.20},
	{0.20, 0.02, 0.10},
	{0.05, 0.02, 0.40},
	{0.00, 0.02, 0.00},
};
