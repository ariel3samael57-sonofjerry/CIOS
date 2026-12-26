import subprocess, json
hosts = {}
for name, cmd in [("contabo", None), ("kamatera", "kamatera"), ("ec2", "ec2")]:
    if cmd is None:
        r = subprocess.run(["sudo","sshd","-T"], capture_output=True, text=True)
        txt = r.stdout
        d = subprocess.run(["bash","-c","grep -Rhs stop-dns-rebind /etc/dnsmasq.conf /etc/dnsmasq.d/ 2>/dev/null; dnsmasq --version | head -1"], capture_output=True, text=True).stdout
    else:
        txt = subprocess.run(["ssh","-F","/home/hatch/.ssh/config",cmd,"sudo sshd -T 2>/dev/null"], capture_output=True, text=True).stdout
        d = subprocess.run(["ssh","-F","/home/hatch/.ssh/config",cmd,"grep -Rhs stop-dns-rebind /etc/dnsmasq.conf /etc/dnsmasq.d/ 2>/dev/null; dnsmasq --version 2>/dev/null | head -1"], capture_output=True, text=True).stdout
    kv = {}
    for line in txt.splitlines():
        p = line.split(None,1)
        if len(p)==2: kv[p[0]] = p[1]
    hosts[name] = {"sshd": kv, "dnsmasq_rebind": ("stop-dns-rebind" in d), "dnsmasq_version": d.strip().splitlines()[-1] if d.strip() else ""}
open("/root/cios/security/siege/bughunt/hosts.json","w").write(json.dumps(hosts, indent=1))
print("collected:", list(hosts))
