#include "cios.h"

void generate_q4_pdf(void) {
    cios_model("gemini");
    cios_correlation_breakdown(2026, 4);
    cios_pdf_emit("2026-Q4-breakdown.pdf");
}
