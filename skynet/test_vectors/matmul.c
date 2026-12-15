static int matmul_test(void) {
    int a[2][2] = {{1,2},{3,4}};
    int b[2][2] = {{5,6},{7,8}};
    int c[2][2] = {{0}};
    for (int i=0;i<2;i++) for (int j=0;j<2;j++) for (int k=0;k<2;k++) c[i][j] += a[i][k]*b[k][j];
    return c[0][0]==19 && c[0][1]==22 && c[1][0]==43 && c[1][1]==50;
}
