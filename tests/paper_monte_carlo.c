int paper_monte_carlo(void) {
    unsigned long s = 0x12345678UL, pos = 1000, wins = 0;
    for (int i = 0; i < 10000; i++) {
        s = s * 1103515245UL + 12345;
        long r = (long)(s >> 16) % 200 - 100;
        long newpos = pos + (pos * r) / 1000;
        if (newpos > 0 && newpos < 100000) { pos = (unsigned long)newpos; wins++; }
    }
    return (wins > 5000) ? 0 : 1;
}
