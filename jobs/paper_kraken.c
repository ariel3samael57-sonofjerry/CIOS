#include "cios.h"

void paper_kraken_report(void) {
    cios_model("gemini", "groq", "openrouter", "local");
    generate_pdf("top50_evolved_strategies.pdf");
}
