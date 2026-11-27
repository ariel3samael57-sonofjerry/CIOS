#include <kernel/fs.h>
#include <kernel/vm.h>
#include <kernel/tty.h>

static int dev_console_open(struct inode *inode, struct file *file) {
    return tty_open(inode->i_rdev, file);
}

static ssize_t dev_console_read(struct file *file, char __user *buf, size_t count, loff_t *ppos) {
    return tty_read(file, buf, count, ppos);
}

static ssize_t dev_console_write(struct file *file, const char __user *buf, size_t count, loff_t *ppos) {
    return tty_write(file, buf, count, ppos);
}

static int dev_null_open(struct inode *inode, struct file *file) {
    return 0;
}

static ssize_t dev_null_read(struct file *file, char __user *buf, size_t count, loff_t *ppos) {
    return 0;
}

static ssize_t dev_null_write(struct file *file, const char __user *buf, size_t count, loff_t *ppos) {
    return count;
}

static int dev_zero_open(struct inode *inode, struct file *file) {
    return 0;
}

static ssize_t dev_zero_read(struct file *file, char __user *buf, size_t count, loff_t *ppos) {
    memset(buf, 0, count);
    return count;
}

static ssize_t dev_zero_write(struct file *file, const char __user *buf, size_t count, loff_t *ppos) {
    return count;
}

void init_devfs(void) {
    register_chrdev(1, "console", &dev_console_fops);
    register_chrdev(3, "null", &dev_null_fops);
    register_chrdev(5, "zero", &dev_zero_fops);
}
