#!/usr/bin/env python3
"""Dimension Core PQC inventory gatherer — executed evidence from live configs.
Writes pqc_facts.txt (key=value ints) for the Seal dossier program.
Read-only: inspects sshd -T, ssh -Q, wg conf (PSK count only, never values),
openssl capabilities, canary cert, GPG public key, dnsmasq DNSSEC config.
"""
import re
import subprocess
from pathlib import Path

OUT = Path("/root/cios/security/dimension-core/pqc_facts.txt")


def sh(cmd, timeout=15):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout
    except Exception:
        return ""


def main():
    f = {}
    sshd_t = sh(["sshd", "-T"])
    kex = ""
    for line in sshd_t.splitlines():
        if line.startswith("kexalgorithms "):
            kex = line.split(" ", 1)[1]
    f["ssh_kex_sntrup_first"] = 1 if kex.startswith("sntrup761x25519") else 0
    f["ssh_kex_sntrup_present"] = 1 if "sntrup761x25519" in kex else 0
    q = sh(["ssh", "-Q", "kex"])
    f["ssh_mlkem_available"] = 1 if "mlkem" in q.lower() else 0
    try:
        ver = subprocess.run(["ssh", "-V"], capture_output=True, text=True,
                             timeout=10).stderr
    except Exception:
        ver = ""
    m = re.search(r"OpenSSH_([0-9.]+)", ver)
    f["ssh_version_x10"] = int(float(".".join(m.group(1).split(".")[:2])) * 10) if m else 0
    ciphers = ""
    for line in sshd_t.splitlines():
        if line.startswith("ciphers "):
            ciphers = line
    f["ssh_cipher_aes128_present"] = 1 if "aes128" in ciphers else 0
    f["ssh_cipher_chacha_present"] = 1 if "chacha20-poly1305" in ciphers else 0
    f["ssh_cipher_aes256_present"] = 1 if "aes256" in ciphers else 0

    wg = Path("/etc/wireguard/wg0.conf").read_text(errors="replace")
    f["wg_psk_count"] = wg.count("PresharedKey")
    f["wg_peer_count"] = wg.count("[Peer]")

    kem = sh(["openssl", "list", "-kem-algorithms"])
    f["openssl_mlkem768"] = 1 if "ML-KEM-768" in kem else 0
    f["openssl_x25519mlkem768"] = 1 if "X25519MLKEM768" in kem else 0
    ver2 = sh(["openssl", "version"])
    m2 = re.search(r"Library: OpenSSL ([0-9.]+)", ver2) or re.search(r"OpenSSL ([0-9.]+)", ver2)
    f["openssl_version_x10"] = int(float(".".join(m2.group(1).split(".")[:2])) * 10) if m2 else 0

    cert = sh(["ssh", "-i", "/root/.ssh/cios-board-mirror", "-o", "BatchMode=yes",
               "-o", "ConnectTimeout=8", "ec2-user@10.8.0.2",
               "sudo -n openssl x509 -in /etc/cios-canary/cert.pem -noout -text 2>/dev/null"])
    f["canary_cert_rsa2048"] = 1 if "Public-Key: (2048 bit)" in cert else 0
    f["canary_cert_rsa"] = 1 if "rsaEncryption" in cert else 0
    f["canary_cert_checked"] = 1 if cert else 0

    gpg = sh(["gpg", "--show-keys", "--with-colons",
              "/root/cios/out/hf-storage/backup-hf-public.asc"])
    rsa_bits = 0
    for line in gpg.splitlines():
        parts = line.split(":")
        if parts and parts[0] == "pub" and len(parts) > 3 and parts[3] == "1":
            rsa_bits = int(parts[2] or 0)
    f["gpg_backup_rsa_bits"] = rsa_bits
    f["gpg_backup_checked"] = 1 if gpg else 0

    phone_conf = Path("/etc/dnsmasq.d/cios-phone.conf").read_text(errors="replace")
    f["dnssec_validation_on"] = 1 if re.search(r"^dnssec\s*$", phone_conf, re.M) else 0
    anchor = Path("/usr/share/dnsmasq/trust-anchors.conf").read_text(errors="replace")
    f["dnssec_anchor_present"] = 1 if "DS record" in anchor else 0

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(f"{k}={v}" for k, v in sorted(f.items())) + "\n")
    print(OUT.read_text())


if __name__ == "__main__":
    main()
