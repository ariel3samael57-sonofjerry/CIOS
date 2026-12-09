void test_paper_krakenbot_stop_loss_variants_under_slippage(void) {
    /* paper-mode stop-loss with 0.1% and 0.5% slippage */
    int r = krakenbot_stop_loss_paper(10000, 50, 5);
    if (r != 0) test_fail();
}
