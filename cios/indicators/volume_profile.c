#include <stdint.h>
#include <string.h>

typedef struct {
    double price;
    double volume;
} vp_bin_t;

typedef struct {
    vp_bin_t *bins;
    size_t bin_count;
    double min_price;
    double max_price;
    double bin_width;
    double total_volume;
    double poc_price;
    double value_area_high;
    double value_area_low;
    int initialized;
} volume_profile_t;

int vp_init(volume_profile_t *vp, size_t bin_count, double min_price, double max_price) {
    if (!vp || bin_count == 0 || min_price >= max_price) return -1;
    vp->bins = (vp_bin_t *)calloc(bin_count, sizeof(vp_bin_t));
    if (!vp->bins) return -1;
    vp->bin_count = bin_count;
    vp->min_price = min_price;
    vp->max_price = max_price;
    vp->bin_width = (max_price - min_price) / (double)bin_count;
    vp->total_volume = 0.0;
    vp->poc_price = 0.0;
    vp->value_area_high = 0.0;
    vp->value_area_low = 0.0;
    vp->initialized = 1;
    return 0;
}

void vp_free(volume_profile_t *vp) {
    if (vp && vp->initialized) {
        free(vp->bins);
        vp->bins = NULL;
        vp->initialized = 0;
    }
}

int vp_add_trade(volume_profile_t *vp, double price, double volume) {
    if (!vp || !vp->initialized || volume < 0.0) return -1;
    if (price < vp->min_price || price > vp->max_price) return -1;
    
    size_t idx = (size_t)((price - vp->min_price) / vp->bin_width);
    if (idx >= vp->bin_count) idx = vp->bin_count - 1;
    
    vp->bins[idx].price = price;
    vp->bins[idx].volume += volume;
    vp->total_volume += volume;
    return 0;
}

void vp_compute_poc(volume_profile_t *vp) {
    if (!vp || !vp->initialized || vp->total_volume == 0.0) return;
    
    double max_vol = -1.0;
    size_t poc_idx = 0;
    for (size_t i = 0; i < vp->bin_count; i++) {
        if (vp->bins[i].volume > max_vol) {
            max_vol = vp->bins[i].volume;
            poc_idx = i;
        }
    }
    vp->poc_price = vp->min_price + (poc_idx + 0.5) * vp->bin_width;
}

void vp_compute_value_area(volume_profile_t *vp, double va_percent) {
    if (!vp || !vp->initialized || vp->total_volume == 0.0) return;
    if (va_percent <= 0.0 || va_percent > 1.0) va_percent = 0.70;
    
    vp_compute_poc(vp);
    
    size_t poc_idx = (size_t)((vp->poc_price - vp->min_price) / vp->bin_width);
    if (poc_idx >= vp->bin_count) poc_idx = vp->bin_count - 1;
    
    double target_vol = vp->total_volume * va_percent;
    double current_vol = vp->bins[poc_idx].volume;
    
    size_t high_idx = poc_idx;
    size_t low_idx = poc_idx;
    
    while (current_vol < target_vol && (high_idx < vp->bin_count - 1 || low_idx > 0)) {
        double vol_above = (high_idx < vp->bin_count - 1) ? vp->bins[high_idx + 1].volume : 0.0;
        double vol_below = (low_idx > 0) ? vp->bins[low_idx - 1].volume : 0.0;
        
        if (vol_above >= vol_below) {
            if (high_idx < vp->bin_count - 1) {
                high_idx++;
                current_vol += vp->bins[high_idx].volume;
            }
        } else {
            if (low_idx > 0) {
                low_idx--;
                current_vol += vp->bins[low_idx].volume;
            }
        }
    }
    
    vp->value_area_high = vp->min_price + (high_idx + 1.0) * vp->bin_width;
    vp->value_area_low = vp->min_price + (double)low_idx * vp->bin_width;
}

double vp_get_bin_volume(volume_profile_t *vp, double price) {
    if (!vp || !vp->initialized) return 0.0;
    if (price < vp->min_price || price > vp->max_price) return 0.0;
    
    size_t idx = (size_t)((price - vp->min_price) / vp->bin_width);
    if (idx >= vp->bin_count) idx = vp->bin_count - 1;
    return vp->bins[idx].volume;
}

int vp_is_in_value_area(volume_profile_t *vp, double price) {
    if (!vp || !vp->initialized) return 0;
    if (price < vp->value_area_low || price > vp->value_area_high) return 0;
    return 1;
}

void vp_reset(volume_profile_t *vp) {
    if (vp && vp->initialized) {
        memset(vp->bins, 0, vp->bin_count * sizeof(vp_bin_t));
        vp->total_volume = 0.0;
        vp->poc_price = 0.0;
        vp->value_area_high = 0.0;
        vp->value_area_low = 0.0;
    }
}

size_t vp_get_bin_count(volume_profile_t *vp) {
    return (vp && vp->initialized) ? vp->bin_count : 0;
}

double vp_get_total_volume(volume_profile_t *vp) {
    return (vp && vp->initialized) ? vp->total_volume : 0.0;
}

double vp_get_poc_price(volume_profile_t *vp) {
    return (vp && vp->initialized) ? vp->poc_price : 0.0;
}

double vp_get_value_area_high(volume_profile_t *vp) {
    return (vp && vp->initialized) ? vp->value_area_high : 0.0;
}

double vp_get_value_area_low(volume_profile_t *vp) {
    return (vp && vp->initialized) ? vp->value_area_low : 0.0;
}
