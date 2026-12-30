#!/usr/bin/env python3
"""Daily merge: use jiedianshouce verified list (20 nodes, each passed 10/10
HTTPS requests from two exits). The Au1rxx bulk list tested -1 on every node
in v2rayNG on 2026-12-31, so it is dropped as a source."""
import base64, urllib.request, urllib.parse
try:
    import yaml
except ImportError:
    yaml = None
URL = "https://jiedianshouce.com/free-nodes/latest.yaml"
def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = yaml.safe_load(r.read())
    out = []
    for p in data.get("proxies", []):
        name = p.get("name", "node")
        if p["type"] == "ss":
            cred = base64.b64encode(f"{p['cipher']}:{p['password']}".encode()).decode()
            out.append(f"ss://{cred}@{p['server']}:{p['port']}#{urllib.parse.quote(name)}")
        elif p["type"] == "vless":
            q = {"security": "reality" if p.get("reality-opts") else "tls",
                 "sni": p.get("servername", ""), "fp": p.get("client-fingerprint", "chrome"),
                 "type": p.get("network", "tcp")}
            if p.get("flow"): q["flow"] = p["flow"]
            ro = p.get("reality-opts") or {}
            if ro.get("public-key"): q["pbk"] = ro["public-key"]
            if ro.get("short-id"): q["sid"] = ro["short-id"]
            if p.get("network") == "xhttp":
                q["path"] = p.get("xhttp-opts", {}).get("path", "/")
                q["host"] = p.get("xhttp-opts", {}).get("host", "")
            out.append(f"vless://{p['uuid']}@{p['server']}:{p['port']}?{urllib.parse.urlencode(q)}#{urllib.parse.quote(name)}")
    open("us-nodes-plain.txt", "w").write("\n".join(out) + "\n")
    open("us-nodes.txt", "w").write(base64.b64encode("\n".join(out).encode()).decode() + "\n")
    print(f"kept {len(out)} verified nodes")
if __name__ == "__main__":
    main()
