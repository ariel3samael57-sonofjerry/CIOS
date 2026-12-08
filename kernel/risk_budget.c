/* paper-only configurable risk budget allocator stub */
int cios_risk_budget_alloc(int cfg_budget) {
    if (cfg_budget < 0) return 0;
    return cfg_budget;
}
