#include <stdio.h>
void export_paper_krakenbot_summary(double wr, double aw, double lr, double al) {
    double er = (wr * aw) / (lr * al);
    printf("expectancy_ratio:%.4f\n", er);
}
