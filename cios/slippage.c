#include <stdint.h>
#include <stddef.h>

typedef struct {
    double price;
    double size;
} BookLevel;

typedef struct {
    const BookLevel *levels;
    size_t count;
} Book;

double cios_slippage(const Book *book, double order_size) {
    if (!book || !book->levels || book->count == 0 || order_size <= 0.0) {
        return 0.0;
    }

    double total_cost = 0.0;
    double remaining = order_size;

    for (size_t i = 0; i < book->count && remaining > 0.0; i++) {
        double available = book->levels[i].size;
        double fill_size = (remaining < available) ? remaining : available;
        total_cost += fill_size * book->levels[i].price;
        remaining -= fill_size;
    }

    if (remaining > 0.0) {
        return -1.0;
    }

    double avg_price = total_cost / order_size;
    double ref_price = book->levels[0].price;

    if (ref_price == 0.0) {
        return 0.0;
    }

    return (avg_price - ref_price) / ref_price;
}

double cios_impact_bps(const Book *book, double order_size) {
    double slip = cios_slippage(book, order_size);
    if (slip < 0.0) {
        return -1.0;
    }
    return slip * 10000.0;
}
