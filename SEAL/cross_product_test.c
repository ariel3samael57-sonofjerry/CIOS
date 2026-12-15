static int cross3(int a[3], int b[3], int r[3]) {
    r[0] = a[1]*b[2] - a[2]*b[1];
    r[1] = a[2]*b[0] - a[0]*b[2];
    r[2] = a[0]*b[1] - a[1]*b[0];
    return 0;
}

static int cross_test_vecs[1][6] = {{1,0,0,0,1,0}};
