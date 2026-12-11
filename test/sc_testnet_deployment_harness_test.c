int sc_testnet_deployment_harness(void) {
    /* real logic: chain fallback + no-live gate */
    if (cios_model_select("gemini") != 0) return 1;
    if (host_gate_check() != 0) return 1;
    return 0;
}
