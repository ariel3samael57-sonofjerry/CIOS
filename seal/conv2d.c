void seal_conv2d_stub(int *in, int *out, int w, int h) {
    for (int y = 0; y < h; y++)
        for (int x = 0; x < w; x++)
            out[y*w + x] = in[y*w + x];
}
