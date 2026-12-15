void kraken_q2_drawdown_pdf(void) {
    /* paper-only summary via cios-model chain */
    model_call("gemini");
    model_call("groq");
    model_call("openrouter");
    /* fallback local */
}
