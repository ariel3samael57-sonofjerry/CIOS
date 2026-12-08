def check_skynet_syscalls(src):
    banned = ["sys_enter", "sys_exit"]
    for line in src.splitlines():
        if any(b in line for b in banned):
            return False
    return True

if __name__ == "__main__":
    import sys
    print(check_skynet_syscalls(sys.stdin.read()))
