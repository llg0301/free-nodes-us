#!/usr/bin/env python3
import base64, re, sys, urllib.request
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
    # try whole-file base64
    try:
        dec = base64.b64decode(text + "=" * (-len(text) % 4)).decode("utf-8", "ignore")
        if "\n" in dec and ("://" in dec):
            return [l.strip() for l in dec.splitlines() if "://" in l]
    except Exception:
        pass
    for l in text.splitlines():
        l=l.strip()
        if not l: continue
        if "://" in l:
            lines.append(l)
        else:
            try:
                dec = base64.b64decode(l + "=" * (-len(l) % 4)).decode("utf-8","ignore").strip()
                if "://" in dec: lines.append(dec)
            except Exception: pass
    return lines
seen=set(); out=[]
for url in SOURCES:
    try:
        lines = decode_lines(fetch(url))
        print(f"{url}: {len(lines)} lines", file=sys.stderr)
        for l in lines:
            # keep US-tagged, or if source is US-only file keep all
            if "Au1rxx" in url and "US" in url:
                keep=True
            else:
                keep=bool(US.search(l))
            if keep and l not in seen:
                seen.add(l); out.append(l)
    except Exception as e:
        print(f"FAIL {url}: {e}", file=sys.stderr)
print(f"total US: {len(out)}", file=sys.stderr)
open("us-nodes.txt","w").write(base64.b64encode("\n".join(out).encode()).decode()+"\n")
open("us-nodes-plain.txt","w").write("\n".join(out)+"\n")
