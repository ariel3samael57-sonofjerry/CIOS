// Skynet linalg det test vectors (paper only)
static int det2(int m[4]) { return m[0]*m[3]-m[1]*m[2]; }
// vecs: [[1,0,0,1]]->1  [[1,2,3,4]]->-2  [[2,1,1,2]]->3
