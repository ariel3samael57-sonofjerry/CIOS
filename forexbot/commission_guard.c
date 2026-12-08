int commission_guard(int gpu_credits) {
    if (gpu_credits <= 0) return 0;
    return 1;
}
