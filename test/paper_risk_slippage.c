static int test_paper_risk_slippage(void) {
    double pos = 100.0;
    double slip = 0.02;
    double risk = pos * (1.0 + slip);
    if (risk <= pos) return 0;
    return 1;
}

CIOS_TEST(paper_risk_slippage, test_paper_risk_slippage)
