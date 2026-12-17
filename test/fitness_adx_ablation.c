float fitness_adx(float base, float adx, float w) {
    if (adx < 20.0f) return base * (1.0f - w);
    return base * (1.0f + w * (adx - 20.0f) / 80.0f);
}
