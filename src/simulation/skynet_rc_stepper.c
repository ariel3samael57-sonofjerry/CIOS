void skynet_stepper_rc(float *vc, float vin, float r, float c, float dt) {
    if (r <= 0.0f || c <= 0.0f || dt <= 0.0f) return;
    float tau = r * c;
    *vc += (vin - *vc) * (dt / tau);
}
