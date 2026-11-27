/*
 * Free-standing C11 USB HID driver for x86_64/aarch64/riscv64
 *
 * Copyright (C) 2023 Your Name <your.email@example.com>
 *
 * This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */

#include "kernel.h"
#include "usb.h"
#include "hid.h"

static int usb_hid_probe(struct usb_device *udev)
{
    struct hid_device *hdev;

    hdev = hid_allocate_device(udev);
    if (!hdev)
        return -ENOMEM;

    if (hid_parse(hdev))
        goto err_free_hdev;

    if (hid_configure(hdev))
        goto err_free_hdev;

    list_add(&hdev->list, &hid_devices);
    return 0;

err_free_hdev:
    hid_free_device(hdev);
    return -EINVAL;
}

static void usb_hid_remove(struct usb_device *udev)
{
    struct hid_device *hdev;

    list_for_each_entry(hdev, &hid_devices, list) {
        if (hdev->udev == udev) {
            list_del(&hdev->list);
            hid_free_device(hdev);
            break;
        }
    }
}

struct usb_driver usb_hid_driver = {
    .probe = usb_hid_probe,
    .remove = usb_hid_remove,
    .id_table = usb_hid_id_table,
};

void usb_hid_init(void)
{
    usb_register_driver(&usb_hid_driver);
}

void usb_hid_exit(void)
{
    usb_deregister_driver(&usb_hid_driver);
}
