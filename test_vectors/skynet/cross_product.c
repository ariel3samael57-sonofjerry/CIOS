/* paper-only cross product test vectors */
static int cross3(int a[3], int b[3], int r[3]) {
    r[0] = a[1]*b[2] - a[2]*b[1];
    r[1] = a[2]*b[0] - a[0]*b[2];
    r[2] = a[0]*b[1] - a[1]*b[0];
    return 0;
}
static const int tv[][9] = {
    {1,0,0, 0,1,0, 0,0,1},
    {2,3,4, 5,6,7, -3,6,-3},
};
