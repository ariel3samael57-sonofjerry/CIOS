// paper-only; freestanding C11
static int mul3(const float a[3][3], const float b[3][3], float r[3][3]) {
    for (int i=0;i<3;i++) for (int j=0;j<3;j++) {
        r[i][j]=a[i][0]*b[0][j]+a[i][1]*b[1][j]+a[i][2]*b[2][j];
    }
    return 0;
}
int engres_rotation_test(void) {
    float rz[3][3]={{0,-1,0},{1,0,0},{0,0,1}};
    float id[3][3]={{1,0,0},{0,1,0},{0,0,1}};
    float tmp[3][3];
    mul3(rz,rz,tmp);
    mul3(tmp,rz,id);
    return (id[0][0]==1&&id[1][1]==1&&id[2][2]==1)?0:1;
}
