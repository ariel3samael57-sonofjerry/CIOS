static const char *dim_hover(const char *name) {
    if (!name) return 0;
    if (name[0]=='d' && name[1]=='i' && name[2]=='m') return "dimensional type";
    return 0;
}
