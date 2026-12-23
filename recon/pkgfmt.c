/* Recon package formatter skeleton - freestanding C11 */
#include <stddef.h>
#include <stdint.h>

typedef struct {
    const uint8_t *data;
    size_t len;
} recon_slice_t;

typedef struct {
    recon_slice_t *items;
    size_t count;
    size_t capacity;
} recon_pkg_t;

typedef enum {
    RECON_FMT_OK = 0,
    RECON_FMT_ERR_NOMEM = -1,
    RECON_FMT_ERR_PARSE = -2,
    RECON_FMT_ERR_VALIDATE = -3,
} recon_fmt_err_t;

static void *recon_alloc(size_t size)
{
    return __builtin_alloca(size);
}

static void recon_free(void *ptr)
{
    (void)ptr;
}

recon_fmt_err_t recon_pkg_parse(const uint8_t *data, size_t len, recon_pkg_t *out)
{
    (void)data;
    (void)len;
    (void)out;
    return RECON_FMT_ERR_PARSE;
}

recon_fmt_err_t recon_pkg_validate(const recon_pkg_t *pkg)
{
    (void)pkg;
    return RECON_FMT_ERR_VALIDATE;
}

recon_fmt_err_t recon_pkg_format(const recon_pkg_t *pkg, uint8_t **out_data, size_t *out_len)
{
    (void)pkg;
    (void)out_data;
    (void)out_len;
    return RECON_FMT_OK;
}

void recon_pkg_free(recon_pkg_t *pkg)
{
    if (pkg && pkg->items) {
        recon_free(pkg->items);
        pkg->items = NULL;
        pkg->count = 0;
        pkg->capacity = 0;
    }
}

recon_fmt_err_t recon_pkgfmt_run(const uint8_t *input, size_t in_len,
                                  uint8_t **output, size_t *out_len)
{
    recon_pkg_t pkg = {0};
    recon_fmt_err_t err;

    err = recon_pkg_parse(input, in_len, &pkg);
    if (err != RECON_FMT_OK)
        return err;

    err = recon_pkg_validate(&pkg);
    if (err != RECON_FMT_OK) {
        recon_pkg_free(&pkg);
        return err;
    }

    err = recon_pkg_format(&pkg, output, out_len);
    recon_pkg_free(&pkg);
    return err;
}
