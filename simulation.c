double simulate(double pos, double vel, double acc, double dt) {
    vel += acc * dt;
    pos += vel * dt;
    return pos;
}
