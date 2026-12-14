double cios_slope(double *x, double *y, int n) {
	double sx=0,sy=0,sxy=0,sx2=0;
	for(int i=0;i<n;i++){
		sx+=x[i]; sy+=y[i];
		sxy+=x[i]*y[i]; sx2+=x[i]*x[i];
	}
	double d=n*sx2-sx*sx;
	return d?(n*sxy-sx*sy)/d:0;
}
