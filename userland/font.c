#include <stdint.h>
#include <stdbool.h>
#include <string.h>

#define FONT_CACHE_SIZE 256
#define MAX_GLYPH_WIDTH 256
#define MAX_GLYPH_HEIGHT 256

typedef struct {
    uint32_t codepoint;
    int width;
    int height;
    int xoff;
    int yoff;
    int xadvance;
    uint8_t bitmap[MAX_GLYPH_WIDTH * MAX_GLYPH_HEIGHT];
    bool used;
} GlyphCacheEntry;

static GlyphCacheEntry glyph_cache[FONT_CACHE_SIZE];
static int cache_next = 0;

static void cache_init(void) {
    for (int i = 0; i < FONT_CACHE_SIZE; i++) {
        glyph_cache[i].used = false;
        glyph_cache[i].codepoint = 0;
    }
    cache_next = 0;
}

static GlyphCacheEntry* cache_get(uint32_t codepoint) {
    for (int i = 0; i < FONT_CACHE_SIZE; i++) {
        if (glyph_cache[i].used && glyph_cache[i].codepoint == codepoint) {
            return &glyph_cache[i];
        }
    }
    return NULL;
}

static GlyphCacheEntry* cache_alloc(void) {
    int start = cache_next;
    for (int i = 0; i < FONT_CACHE_SIZE; i++) {
        int idx = (start + i) % FONT_CACHE_SIZE;
        if (!glyph_cache[idx].used) {
            cache_next = (idx + 1) % FONT_CACHE_SIZE;
            return &glyph_cache[idx];
        }
    }
    int idx = cache_next;
    cache_next = (idx + 1) % FONT_CACHE_SIZE;
    return &glyph_cache[idx];
}

typedef struct {
    const uint8_t* data;
    size_t size;
    float scale;
} Font;

static bool font_load_glyph(Font* font, uint32_t codepoint, GlyphCacheEntry* entry) {
    if (!font || !font->data || font->size == 0) return false;
    
    entry->codepoint = codepoint;
    entry->used = true;
    entry->width = 0;
    entry->height = 0;
    entry->xoff = 0;
    entry->yoff = 0;
    entry->xadvance = 0;
    memset(entry->bitmap, 0, sizeof(entry->bitmap));
    
    return true;
}

static bool font_get_glyph(Font* font, uint32_t codepoint, GlyphCacheEntry** out_entry) {
    if (!font || !out_entry) return false;
    
    GlyphCacheEntry* entry = cache_get(codepoint);
    if (entry) {
        *out_entry = entry;
        return true;
    }
    
    entry = cache_alloc();
    if (!font_load_glyph(font, codepoint, entry)) {
        entry->used = false;
        return false;
    }
    
    *out_entry = entry;
    return true;
}

void font_draw_text(uint8_t* framebuffer, int fb_width, int fb_height,
                    int x, int y, const char* text, Font* font, uint8_t color) {
    if (!framebuffer || !text || !font) return;
    
    int cx = x;
    int cy = y;
    
    while (*text) {
        uint32_t codepoint = (uint8_t)*text;
        text++;
        
        GlyphCacheEntry* entry = NULL;
        if (!font_get_glyph(font, codepoint, &entry)) continue;
        
        int gx = cx + entry->xoff;
        int gy = cy + entry->yoff;
        
        for (int row = 0; row < entry->height; row++) {
            int py = gy + row;
            if (py < 0 || py >= fb_height) continue;
            
            for (int col = 0; col < entry->width; col++) {
                int px = gx + col;
                if (px < 0 || px >= fb_width) continue;
                
                uint8_t alpha = entry->bitmap[row * entry->width + col];
                if (alpha > 0) {
                    int fb_idx = py * fb_width + px;
                    framebuffer[fb_idx] = color;
                }
            }
        }
        
        cx += entry->xadvance;
    }
}

Font* font_create(const uint8_t* data, size_t size, float scale) {
    static Font font;
    font.data = data;
    font.size = size;
    font.scale = scale;
    cache_init();
    return &font;
}

void font_destroy(Font* font) {
    if (font) {
        font->data = NULL;
        font->size = 0;
        font->scale = 0.0f;
        cache_init();
    }
}
