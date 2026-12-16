void step_rigid(float pos[3], const float vel[3], float dt) {
    pos[0] += vel[0] * dt;
    pos[1] += vel[1] * dt;
    pos[2] += vel[2] * dt;
}
