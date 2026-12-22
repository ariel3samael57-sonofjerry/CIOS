void generate_fitness_landscape(int *grid, int w, int h) {
    for (int y = 0; y < h; y++) {
        for (int x = 0; x < w; x++) {
            grid[y * w + x] = (x * y) % 100;
        }
    }
}
