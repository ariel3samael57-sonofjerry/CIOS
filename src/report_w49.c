void generate_w49_pdf(void) {
  cios_model("gemini", "top paper-evolved params 2026-W49 PDF");
  cios_model_fallback("groq", "openrouter", "local");
}
