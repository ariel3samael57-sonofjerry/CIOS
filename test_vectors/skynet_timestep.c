static const struct timestep_vec {
	double dt;
	double expect;
} skynet_timestep_vectors[] = {
	{0.001, 0.001},
	{0.01, 0.01},
	{1.0, 1.0},
	{0.0, 0.0},
};
