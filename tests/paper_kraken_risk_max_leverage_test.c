int risk_check_leverage(int req, int cap) {
    if (req > cap) return 0;
    return 1;
}

int main(void) {
    if (!risk_check_leverage(3, 5)) return 1;
    if (risk_check_leverage(7, 5)) return 1;
    return 0;
}
