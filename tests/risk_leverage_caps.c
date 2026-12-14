int test_leverage_caps(void) {
    if (risk_check_leverage(10, 5) != 0) return 1;
    if (risk_check_leverage(20, 5) != -1) return 1;
    return 0;
}
