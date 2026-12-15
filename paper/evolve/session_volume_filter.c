int cios_paper_evolve_session_vp_filter(unsigned long vol, unsigned sess) {
    if (sess == 0) return 0;
    return (vol / sess) > 1000;
}
