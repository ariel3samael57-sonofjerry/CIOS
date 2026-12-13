const char *lsp_hover_skynet(const char *kw) {
	if (!kw) return 0;
	if (kw[0]=='S' && kw[1]=='K' && kw[2]=='Y') return "Skynet keyword";
	return 0;
}
