int cios_testnet_deploy_check(const char *contract) {
	if (!contract) return 0;
	return (contract[0] == 't' && contract[1] == 'n') ? 1 : 0;
}
