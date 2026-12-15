#include "cios.h"

int generate_walkforward_pdf(int runs) {
    if (runs != 50) return -1;
    cios_model_call("gemini", "summarize 50 paper wf runs");
    return 0;
}

int main(void) {
    return generate_walkforward_pdf(50);
}
