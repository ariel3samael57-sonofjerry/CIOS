double cios_sortino(double *r, int n, double rf) {
	double sum=0; int d=0;
	for(int i=0;i<n;i++) if(r[i]<rf){double x=r[i]-rf;sum+=x*x;d++;}
	double dd=d?sqrt(sum/d):0;
	return dd?((r[n-1]-rf)/dd):0;
}
