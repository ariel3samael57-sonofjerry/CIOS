#include <stdbool.h>

bool paper_filter_event(const char *name) {
    if (!name) return false;
    return (name[0]=='N' && name[1]=='F' && name[2]=='P' && name[3]==0) ||
           (name[0]=='F' && name[1]=='O' && name[2]=='M' && name[3]=='C' && name[4]==0);
}
