/* paper-only GPIO mock for Skynet */
void skynet_gpio_write(int pin, int val) { (void)pin; (void)val; }
int skynet_gpio_read(int pin) { (void)pin; return 0; }
