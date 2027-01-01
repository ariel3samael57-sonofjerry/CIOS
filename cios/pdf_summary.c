#include <stdio.h>
#include <string.h>
#include <stdlib.h>

typedef struct {
    double x;
    double y;
} Point;

typedef struct {
    Point *pts;
    size_t n;
} Front;

static int cmp_points(const void *a, const void *b) {
    const Point *pa = (const Point *)a;
    const Point *pb = (const Point *)b;
    if (pa->x < pb->x) return -1;
    if (pa->x > pb->x) return 1;
    return 0;
}

static int is_dominated(const Point *a, const Point *b) {
    if (a->x <= b->x && a->y <= b->y) {
        if (a->x < b->x || a->y < b->y) return 1;
    }
    return 0;
}

static void extract_pareto(const Front *in, Front *out) {
    out->pts = (Point *)malloc(in->n * sizeof(Point));
    if (!out->pts) return;
    memcpy(out->pts, in->pts, in->n * sizeof(Point));
    qsort(out->pts, in->n, sizeof(Point), cmp_points);
    
    size_t m = 0;
    double max_y = -1e18;
    for (size_t i = 0; i < in->n; i++) {
        if (out->pts[i].y > max_y) {
            out->pts[m++] = out->pts[i];
            max_y = out->pts[i].y;
        }
    }
    out->n = m;
}

static void write_pdf_header(FILE *f) {
    fprintf(f, "%%PDF-1.4\n");
    fprintf(f, "1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n");
    fprintf(f, "2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n");
    fprintf(f, "3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n");
    fprintf(f, "5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n");
}

static void write_pdf_content(FILE *f, const Front *front) {
    fprintf(f, "4 0 obj\n<< /Length 100 >>\nstream\n");
    fprintf(f, "BT\n/F1 12 Tf\n50 750 Td\n(Pareto Front Summary) Tj\n");
    fprintf(f, "0 -20 Td\n(%zu points) Tj\n", front->n);
    
    for (size_t i = 0; i < front->n && i < 10; i++) {
        fprintf(f, "0 -15 Td\n(%.4f, %.4f) Tj\n", front->pts[i].x, front->pts[i].y);
    }
    fprintf(f, "ET\nendstream\nendobj\n");
}

static void write_pdf_xref(FILE *f) {
    fprintf(f, "xref\n0 6\n");
    fprintf(f, "0000000000 65535 f \n");
    fprintf(f, "0000000009 00000 n \n");
    fprintf(f, "0000000058 00000 n \n");
    fprintf(f, "0000000115 00000 n \n");
    fprintf(f, "0000000250 00000 n \n");
    fprintf(f, "0000000350 00000 n \n");
    fprintf(f, "trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n450\n%%EOF\n");
}

int cios_generate_pdf_summary(const Front *front, const char *path) {
    if (!front || !front->pts || front->n == 0) return -1;
    
    Front pareto;
    extract_pareto(front, &pareto);
    if (pareto.n == 0) {
        free(pareto.pts);
        return -1;
    }
    
    FILE *f = fopen(path, "w");
    if (!f) {
        free(pareto.pts);
        return -1;
    }
    
    write_pdf_header(f);
    write_pdf_content(f, &pareto);
    write_pdf_xref(f);
    
    fclose(f);
    free(pareto.pts);
    return 0;
}

#ifdef CIOS_TEST
int main(void) {
    Front input = {
        .n = 4,
        .pts = (Point[]){
            {1.0, 1.0},
            {2.0, 0.5},
            {0.5, 2.0},
            {3.0, 0.1}
        }
    };
    
    int rc = cios_generate_pdf_summary(&input, "/tmp/test_pareto.pdf");
    if (rc != 0) {
        fprintf(stderr, "FAIL: cios_generate_pdf_summary returned %d\n", rc);
        return 1;
    }
    
    FILE *f = fopen("/tmp/test_pareto.pdf", "r");
    if (!f) {
        fprintf(stderr, "FAIL: could not open output file\n");
        return 1;
    }
    
    char buf[1024];
    size_t n = fread(buf, 1, sizeof(buf)-1, f);
    buf[n] = '\0';
    fclose(f);
    
    if (strstr(buf, "Pareto Front Summary") == NULL) {
        fprintf(stderr, "FAIL: missing title in PDF\n");
        return 1;
    }
    
    if (strstr(buf, "0.5000, 2.0000") == NULL) {
        fprintf(stderr, "FAIL: missing Pareto point\n");
        return 1;
    }
    
    if (strstr(buf, "1.0000, 1.0000") != NULL) {
        fprintf(stderr, "FAIL: dominated point included\n");
        return 1;
    }
    
    printf("PASS\n");
    return 0;
}
#endif
