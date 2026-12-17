static const struct {
	const char *tmpl;
	int expect;
} ai_lang_contract_vectors[] = {
	{"vesting(uint256)", 0},
	{"vesting(address)", 1},
	{"template<vesting>()", 0},
	{0, 0}
};
