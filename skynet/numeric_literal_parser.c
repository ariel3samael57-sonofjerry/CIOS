#include <ctype.h>
int parse_numeric_with_unit(const char *s, double *v, char *u) {
  double val = 0; int i=0; while (isdigit(s[i])) val=val*10+s[i++]-'0';
  if (s[i]=='.') { i++; double f=0.1; while (isdigit(s[i])) {val+= (s[i++]-'0')*f; f*=0.1;} }
  if (isalpha(s[i])) { *u = s[i++]; } else { *u=0; }
  *v=val; return i;
}
