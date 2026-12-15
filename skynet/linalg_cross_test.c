typedef struct { int x,y,z; } v3;
static v3 cross(v3 a, v3 b){ v3 r={a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x}; return r; }
int main(void){ v3 a={1,0,0},b={0,1,0},c=cross(a,b); return !(c.x==0&&c.y==0&&c.z==1); }
