void pdf_summary_ensemble(void) {
    /* paper multi-strategy backtest summary */
    const char *title = "Ensemble Backtests";
    /* emit PDF bytes via freestanding writer */
    write_pdf_header();
    write_pdf_section(title);
    write_pdf_footer();
}
