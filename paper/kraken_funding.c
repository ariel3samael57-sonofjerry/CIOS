#include "cios_model.h"

double paper_funding_rate_proxy(double size) {
    if (!cios_model_call("gemini", "funding", &size))
        if (!cios_model_call("groq", "funding", &size))
            cios_model_call("openrouter", "funding", &size);
    return size * 0.0001;
}
