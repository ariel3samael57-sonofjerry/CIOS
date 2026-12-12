void quat_rotate(const float q[4], const float v[3], float r[3]) {
    float t[3] = {
        2*(q[1]*v[2]-q[2]*v[1]),
        2*(q[2]*v[0]-q[0]*v[2]),
        2*(q[0]*v[1]-q[1]*v[0])
    };
    r[0] = v[0] + q[3]*t[0] + (q[1]*t[2]-q[2]*t[1]);
    r[1] = v[1] + q[3]*t[1] + (q[2]*t[0]-q[0]*t[2]);
    r[2] = v[2] + q[3]*t[2] + (q[0]*t[1]-q[1]*t[0]);
}
