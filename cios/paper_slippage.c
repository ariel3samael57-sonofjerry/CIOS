#include <stdint.h>
#include <math.h>

typedef struct {
    double price;
    double size;
    double vol;
} PaperOrder;

typedef struct {
    double fill_price;
    double slippage_bps;
} PaperFill;

PaperFill cios_paper_execute(const PaperOrder *order) {
    if (!order || order->price <= 0.0 || order->size <= 0.0 || order->vol < 0.0) {
        return (PaperFill){0.0, 0.0};
    }

    double impact = 0.0;
    if (order->vol > 0.0) {
        double depth = 1.0 / (1.0 + order->vol);
        impact = order->size * depth;
    }

    double slippage_bps = 0.0;
    if (order->price > 0.0) {
        slippage_bps = (impact / order->price) * 10000.0;
    }

    double fill_price = order->price * (1.0 + slippage_bps / 10000.0);

    return (PaperFill){fill_price, slippage_bps};
}

int cios_paper_test(void) {
    PaperOrder o = {100.0, 10.0, 0.1};
    PaperFill f = cios_paper_execute(&o);

    if (f.fill_price <= 100.0) return 1;
    if (f.slippage_bps <= 0.0) return 1;

    PaperOrder bad = {0.0, 10.0, 0.1};
    PaperFill fb = cios_paper_execute(&bad);
    if (fb.fill_price != 0.0) return 1;

    return 0;
}
