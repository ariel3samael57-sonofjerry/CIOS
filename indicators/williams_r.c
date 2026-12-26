    if (period == 0 || len == 0) {
        return;
    }

    for (size_t i = 0; i < len; ++i) {
        if (i + 1 < period) {
            out[i] = 0.0;
            continue;
        }

        double highest = high[i];
        double lowest  = low[i];
        for (size_t j = i + 1 - period; j <= i; ++j) {
            if (high[j] > highest) highest = high[j];
            if (low[j]  < lowest)  lowest  = low[j];
        }

        double denominator = highest - lowest;
        if (denominator == 0.0) {
            out[i] = 0.0;
        } else {
            out[i] = (highest - close[i]) / denominator * -100.0;
        }
    }
