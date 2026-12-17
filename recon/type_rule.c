int recon_scan_type_rule(const char *t) {
	if (!t) return 0;
	if (t[0]=='u' && t[1]=='i' && t[2]=='n' && t[3]=='t') return 1;
	if (t[0]=='i' && t[1]=='n' && t[2]=='t') return 1;
	return 0;
}
