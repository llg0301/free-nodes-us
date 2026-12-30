#!/usr/bin/env python3
"""Merge public US nodes, TCP-filter, keep fastest 100.
Real proxy check must be done in v2rayNG (test latency tests all at once);
TCP reachable != proxy usable, so the list is capped at 100, not 1260."""
import base64, re, sys, urllib.request, socket, time, concurrent.futures
SOURCES = [
 "https://github.com/Au1rxx/free-vpn-subscriptions/raw/main/output/by-country/v2ray-base64-US.txt",
 "https://raw.githubusercontent.com/free-nodes/v2rayfree/main/sub",
 "https://Sx7tlb.tosslk.xyz/44b9b6abbf7f7c6868a7e6afa4c853e8",
]
US = re.compile(r"(united\s*states|\bUS\b|美国|🇺🇸)", re.I)
def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()
def decode_lines(data):
    text = data.decode("utf-8", "ignore").strip()
    lines = []
    try:
        dec = base64.b64decode(text + "=" * (-len(text) % 4)).decode("utf-8", "ignore")
        if "\n" in dec and ("://" in dec):
            return [l.strip() for l in dec.splitlines() if "://" in l]
    except Exception:
        pass
    for l in text.splitlines():
        l=l.strip()
        if not l: continue
        if "://" in l: lines.append(l)
        else:
            try:
                dec = base64.b64decode(l + "=" * (-len(l) % 4)).decode("utf-8","ignore").strip()
                if "://" in dec: lines.append(dec)
            except Exception: pass
    return lines
def hostport(l):
    m=re.search(r"@([^:/]+):(\d+)", l)
    return (m.group(1), int(m.group(2))) if m else None
def tcp_test(l):
    p=hostport(l)
    if not p: return None
    t=time.time()
    try:
        s=socket.create_connection(p, timeout=3); s.close(); return (time.time()-t, l)
    except Exception: return None
seen=set(); out=[]
for url in SOURCES:
    try:
        lines = decode_lines(fetch(url))
        print(f"{url}: {len(lines)}", file=sys.stderr)
        for l in lines:
            keep = ("Au1rxx" in url and "US" in url) or bool(US.search(l))
            if keep and l not in seen:
                seen.add(l); out.append(l)
    except Exception as e:
        print(f"FAIL {url}: {e}", file=sys.stderr)
print(f"merged: {len(out)}", file=sys.stderr)
with concurrent.futures.ThreadPoolExecutor(max_workers=50) as ex:
    res=[r for r in ex.map(tcp_test, out) if r]
res.sort(key=lambda x: x[0])
keep=[l for _,l in res[:100]]
print(f"tcp reachable: {len(res)}, kept: {len(keep)}", file=sys.stderr)
open("us-nodes.txt","w").write(base64.b64encode("\n".join(keep).encode()).decode()+"\n")
open("us-nodes-plain.txt","w").write("\n".join(keep)+"\n")
