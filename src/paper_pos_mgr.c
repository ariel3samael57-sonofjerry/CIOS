/* paper-only partial close simulator */
int cios_paper_partial_close(int pos, int qty) {
    if (qty <= 0 || pos <= 0) return pos;
    if (qty > pos) qty = pos;
    return pos - qty;
}
