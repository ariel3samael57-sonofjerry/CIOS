static double det2x2(double a,double b,double c,double d){return a*d-b*c;}
double seal_det4x4(const double m[16]){
  return m[0]*det2x2(m[5],m[6],m[9],m[10])*det2x2(m[15],m[11],m[14],m[13])
       - m[1]*det2x2(m[4],m[6],m[8],m[10])*det2x2(m[15],m[11],m[14],m[12])
       + m[2]*det2x2(m[4],m[5],m[8],m[9])*det2x2(m[15],m[11],m[14],m[13])
       - m[3]*det2x2(m[4],m[5],m[8],m[9])*det2x2(m[14],m[10],m[13],m[12]);
}
