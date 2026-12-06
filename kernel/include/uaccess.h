#ifndef _KERNEL_INCLUDE_UACCESS_H
#define _KERNEL_INCLUDE_UACCESS_H

int copy_from_user(void *to, const void __user *from, unsigned long n);
int copy_to_user(void __user *to, const void *from, unsigned long n);

#endif /* _KERNEL_INCLUDE_UACCESS_H */
