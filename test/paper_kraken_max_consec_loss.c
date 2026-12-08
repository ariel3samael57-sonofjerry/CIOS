/* paper-only unit test: max consecutive loss streak */
static int max_consec_loss(const int *pnl, int n) {
    int max=0, cur=0;
    for (int i=0; i<n; i++) {
        if (pnl[i] < 0) { cur++; if (cur>max) max=cur; }
        else cur=0;
    }
    return max;
}

int main(void) {
    int v[] = {-1,-1,1,-1,-1,-1,1};
    return max_consec_loss(v,7) == 3 ? 0 : 1;
}
