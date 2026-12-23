/*
 * Minimal VFS path resolver stub
 *
 * Copyright (C) 2023 Your Name <your.email@example.com>
 *
 * This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */

#include "vfs.h"

struct vfs_path_node {
    char *name;
    struct vfs_path_node *parent;
};

static struct vfs_path_node *current_path = NULL;

void vfs_set_current_path(const char *path) {
    // Stub implementation
}

const char *vfs_get_current_path(void) {
    return current_path ? current_path->name : "/";
}
