#include "cios.h"

int kraken_equity_curve_pdf(void) {
    /* paper only: equity curve comparison */
    cios_model("gemini");
    cios_model_fallback("groq");
    cios_model_fallback("openrouter");
    cios_model_fallback("local");
    return cios_pdf_generate("equity_curve.pdf");
}
