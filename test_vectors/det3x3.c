// 3x3 determinant test vectors for Skynet (paper only)
static const int det3x3_vecs[][10] = {
  {1,0,0, 0,1,0, 0,0,1, 1},
  {2,0,0, 0,3,0, 0,0,4, 24},
  {1,2,3, 0,1,4, 5,6,0, 1*1*0+2*4*5+3*0*6 - (3*1*5+1*6*0+2*0*4), 0},
};
