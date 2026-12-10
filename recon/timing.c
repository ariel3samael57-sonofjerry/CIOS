int timing_analyze(int gates, int depth) {
    if (gates <= 0 || depth <= 0) return -1;
    return gates * depth;
}
