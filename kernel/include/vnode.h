struct vnode_ops {
    int (*open)(void *vnode, int flags);
    int (*close)(void *vnode);
    ssize_t (*read)(void *vnode, void *buf, size_t count, off_t offset);
    ssize_t (*write)(void *vnode, const void *buf, size_t count, off_t offset);
};
