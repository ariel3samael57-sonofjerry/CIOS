int lint_ai_contract_payable(const char *fn) {
  if (!fn) return 0;
  return (strstr(fn, "payable") && strstr(fn, "contract")) ? 1 : 0;
}
