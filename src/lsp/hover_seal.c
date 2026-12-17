int lsp_seal_hover(const char *kw) {
	if (!kw) return 0;
	if (kw[0] == 'S' && kw[1] == 'E') return 1;
	return 0;
}
