typedef enum { L=0, H=1 } sig;
sig and2(sig a, sig b){return a&b;}
sig or2(sig a, sig b){return a|b;}
sig not1(sig a){return a^H;}
void step(sig *s, unsigned n){
  for(unsigned i=0;i<n;i++) s[i]=and2(s[i],or2(not1(s[i]),s[(i+1)%n]));
}
