#!/usr/bin/env python3
"""CIOS canary listeners: tarpit decoys capturing fingerprints. Logs JSONL.
Ports: 23,2323 (telnet-ish), 2222 fake SSH, 3389,5900,9200,27017 generic,
8080 HTTP decoy, 8443+443 TLS decoy with JA3 capture."""
import socket, threading, json, time, hashlib, struct, ssl, os, sys

LOG = "/var/log/cios-canary.jsonl"
HOST = sys.argv[1] if len(sys.argv) > 1 else "canary"
lock = threading.Lock()

def log(ev):
    ev["ts"] = int(time.time()); ev["host"] = HOST
    with lock:
        with open(LOG, "a") as f: f.write(json.dumps(ev) + "\n")

def tcp_fp(conn):
    try:
        conn.setsockopt(socket.IPPROTO_IP, socket.IP_RECVTTL, 1)
    except Exception: pass
    try:
        info = conn.getsockopt(socket.IPPROTO_TCP, socket.TCP_INFO, 256)
        # tcp_info: tcpi_snd_mss at offset 16 (u32), rcv_wnd offset 84ish; best-effort parse
        mss = struct.unpack_from("I", info, 16)[0]
        return f"mss{mss}"
    except Exception:
        return "mss?"

def ja3_from_hello(data):
    try:
        if len(data) < 5 or data[0] != 0x16: return None
        rec_len = struct.unpack(">H", data[3:5])[0]
        hs = data[5:5+rec_len]
        if hs[0] != 1: return None
        p = 4
        version = struct.unpack(">H", hs[p:p+2])[0]; p += 2 + 32
        sid_len = hs[p]; p += 1 + sid_len
        cs_len = struct.unpack(">H", hs[p:p+2])[0]; p += 2
        ciphers = [struct.unpack(">H", hs[p+i:p+i+2])[0] for i in range(0, cs_len, 2)]; p += cs_len
        comp_len = hs[p]; p += 1 + comp_len
        ext_len = struct.unpack(">H", hs[p:p+2])[0]; p += 2
        exts = []; curves = []; points = []
        end = p + ext_len
        GREASE = {0x0a0a,0x1a1a,0x2a2a,0x3a3a,0x4a4a,0x5a5a,0x6a6a,0x7a7a,0x8a8a,0x9a9a,0xaaaa,0xbaba,0xcaca,0xdada,0xeaea,0xfafa}
        while p + 4 <= end:
            et = struct.unpack(">H", hs[p:p+2])[0]; el = struct.unpack(">H", hs[p+2:p+4])[0]; p += 4
            body = hs[p:p+el]
            if et not in GREASE: exts.append(et)
            if et == 10 and len(body) >= 2:
                cl = struct.unpack(">H", body[0:2])[0]
                curves = [struct.unpack(">H", body[2+i:4+i])[0] for i in range(0, cl, 2) if struct.unpack(">H", body[2+i:4+i])[0] not in GREASE]
            if et == 11 and len(body) >= 1:
                points = list(body[1:1+body[0]])
            p += el
        ciphers = [c for c in ciphers if c not in GREASE]
        s = f"{version},{'-'.join(map(str,ciphers))},{'-'.join(map(str,exts))},{'-'.join(map(str,curves))},{'-'.join(map(str,points))}"
        return hashlib.md5(s.encode()).hexdigest()
    except Exception:
        return None

def handle(conn, addr, port):
    src = addr[0]
    ev = {"src": src, "dport": port, "tcp_fp": tcp_fp(conn)}
    try:
        conn.settimeout(8)
        if port == 2222:
            conn.sendall(b"SSH-2.0-OpenSSH_8.9p1 Ubuntu-3ubuntu0.6\r\n")
            data = conn.recv(512)
            ev["ssh_client"] = data.decode("utf-8", "replace").strip().splitlines()[0][:120] if data else ""
            try:
                data2 = conn.recv(4096)
                ev["ssh_kex_len"] = len(data2)
            except Exception: pass
        elif port in (8443, 443):
            data = conn.recv(4096, socket.MSG_PEEK)
            ev["ja3"] = ja3_from_hello(data)
            try:
                ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
                ctx.load_cert_chain("/etc/cios-canary/cert.pem", "/etc/cios-canary/key.pem")
                s = ctx.wrap_socket(conn, server_side=True)
                req = s.recv(2048)
                ev["http_req"] = req.decode("utf-8", "replace")[:200]
                s.sendall(b"HTTP/1.1 401 Unauthorized\r\nContent-Length: 12\r\n\r\nlogin failed")
                s.close()
            except Exception as e:
                ev["tls_err"] = str(e)[:80]
        elif port == 8080:
            data = conn.recv(4096)
            ev["http_req"] = data.decode("utf-8", "replace")[:300]
            conn.sendall(b"HTTP/1.1 401 Unauthorized\r\nWWW-Authenticate: Basic realm=\"admin\"\r\nContent-Length: 12\r\n\r\nlogin failed")
            try:
                data2 = conn.recv(4096)
                if data2: ev["http_req2"] = data2.decode("utf-8", "replace")[:300]
            except Exception: pass
        else:
            # tarpit: slow banner drip
            banners = {23: b"\xff\xfb\x01login: ", 2323: b"login: ", 3389: b"\x03\x00\x00\x13\x0e\xd0\x00\x00\x12\x34\x00\x02\xf0\x80\x02\x08\x08\x00\x03\x00\x00\x00", 5900: b"RFB 003.008\n", 9200: b'{"error":"unauthorized"}', 27017: b"\x3a\x00\x00\x00"}
            conn.sendall(banners.get(port, b"hello\r\n"))
            data = conn.recv(2048)
            ev["data"] = data[:120].hex()
    except Exception as e:
        ev["err"] = str(e)[:80]
    finally:
        log(ev)
        try: conn.close()
        except Exception: pass

def serve(port):
    s = socket.socket(socket.AF_INET6 if port == 443 else socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        s.bind(("::" if port == 443 else "0.0.0.0", port)); s.listen(50)
    except Exception as e:
        log({"src": "-", "dport": port, "bind_err": str(e)[:100]}); return
    while True:
        try:
            c, a = s.accept()
            threading.Thread(target=handle, args=(c, a, port), daemon=True).start()
        except Exception:
            time.sleep(1)

if __name__ == "__main__":
    ports = [23, 2323, 2222, 3389, 5900, 8080, 8443, 9200, 27017, 443]
    for p in ports: threading.Thread(target=serve, args=(p,), daemon=True).start()
    log({"src": "-", "dport": 0, "event": "canary-start", "ports": ports})
    while True: time.sleep(3600)
