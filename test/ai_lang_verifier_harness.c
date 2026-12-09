/* minimal freestanding test harness */
int verify_ai_lang_testnet(void);

int main(void) {
    if (verify_ai_lang_testnet() != 0)
        return 1;
    return 0;
}
