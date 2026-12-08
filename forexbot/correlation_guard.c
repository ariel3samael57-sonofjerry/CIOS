int forex_same_dir_cap(int proposed) {
    if (proposed < 3) return 3;
    if (proposed > 5) return 5;
    return proposed; /* tuned default 4 */
}
