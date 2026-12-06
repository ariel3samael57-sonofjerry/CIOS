#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/types.h>
#include <assert.h>

#define main passwd_demo_main
#include "../userland/passwd.c"
#undef main

int main(void) {
    struct passwd p;
    assert(parse_passwd("root:x:0:0:root:/root:/bin/bash", &p) == 0);
    assert(p.pw_uid == 0 && p.pw_gid == 0);
    assert(parse_passwd("u:x:100:200::/:/bin/sh", &p) == 0);
    assert(parse_passwd("u:x::", &p) == -1);
    assert(parse_passwd("u:x:a:0", &p) == -1);
    return 0;
}
