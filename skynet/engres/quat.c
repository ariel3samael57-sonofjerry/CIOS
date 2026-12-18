typedef struct { float w,x,y,z; } quat;
quat qrot(float a, float x, float y, float z) {
  float s = (a*0.5f); /* sin/cos stub for freestanding */
  return (quat){1.0f-s*s*0.5f, x*s, y*s, z*s};
}
