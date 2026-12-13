"""Shared helpers: parse IP lists of many formats into merged IPv4 integer intervals (+ IPv6 networks)."""
import gzip
import io
import ipaddress
import json
import re
import zipfile

V4 = r"(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}"
RE_CIDR = re.compile(rf"(?<![\d.])({V4})(?:/(\d{{1,2}}))?(?![\d.])")
RE_RANGE = re.compile(rf"(?<![\d.])({V4})\s*[-,\t ]\s*({V4})(?![\d.])")
RE_V6 = re.compile(r"(?<![0-9a-fA-F:])((?:[0-9a-fA-F]{1,4}:){2,7}[0-9a-fA-F:]*(?:/\d{1,3})?)")


def ip2int(s):
    return int(ipaddress.IPv4Address(s))


def merge(iv):
    iv.sort()
    out = []
    for lo, hi in iv:
        if out and lo <= out[-1][1] + 1:
            if hi > out[-1][1]:
                out[-1][1] = hi
        else:
            out.append([lo, hi])
    return [(a, b) for a, b in out]


def size(iv):
    return sum(b - a + 1 for a, b in iv)


def intersect(a, b):
    """Intersection of two merged interval lists."""
    i = j = 0
    out = []
    while i < len(a) and j < len(b):
        lo, hi = max(a[i][0], b[j][0]), min(a[i][1], b[j][1])
        if lo <= hi:
            out.append((lo, hi))
        if a[i][1] < b[j][1]:
            i += 1
        else:
            j += 1
    return out


def subtract(a, b):
    out = []
    j = 0
    for lo, hi in a:
        cur = lo
        while j < len(b) and b[j][1] < cur:
            j += 1
        k = j
        while k < len(b) and b[k][0] <= hi:
            if b[k][0] > cur:
                out.append((cur, b[k][0] - 1))
            cur = max(cur, b[k][1] + 1)
            k += 1
        if cur <= hi:
            out.append((cur, hi))
    return out


def read_bytes(path):
    with open(path, "rb") as f:
        data = f.read()
    if data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    if path.endswith(".zip") or data[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            data = b"\n".join(z.read(n) for n in z.namelist())
    return data.decode("utf-8", errors="replace")


def parse_text(text, ranges=False, max_prefix_len_drop=0):
    """Return (v4 intervals, v4 entries, wide entries (> /24), v6 networks).
    ranges=True: lines with two IPs are start-end ranges (ipcat, dshield)."""
    iv, n_entries, wide, v6 = [], 0, [], []
    if text.lstrip().startswith(("{", "[")) and '"cidr"' in text[:5000]:
        lines = []
        for l in text.splitlines():
            l = l.strip().rstrip(",")
            if not l.startswith("{"):
                continue
            try:
                lines.append(json.loads(l).get("cidr", ""))
            except ValueError:
                pass
        text = "\n".join(lines)
    for line in text.splitlines():
        s = line.split("#", 1)[0].split(";", 1)[0].strip() if not line.lstrip().startswith("<") else line
        if not s:
            continue
        if ranges:
            m = RE_RANGE.search(s)
            if m:
                lo, hi = ip2int(m.group(1)), ip2int(m.group(2))
                if lo <= hi:
                    iv.append((lo, hi)); n_entries += 1
                    if hi - lo + 1 > 256:
                        wide.append((lo, hi))
                continue
        found = False
        for m in RE_CIDR.finditer(s):
            ip, pl = m.group(1), m.group(2)
            pl = int(pl) if pl is not None else 32
            if pl > 32:
                continue
            net = ipaddress.IPv4Network(f"{ip}/{pl}", strict=False)
            lo, hi = int(net.network_address), int(net.broadcast_address)
            iv.append((lo, hi)); n_entries += 1; found = True
            if pl < 24:
                wide.append((lo, hi))
            if "<" not in s:  # one entry per plain line; HTML/RSS may hold many
                break
        if not found and ":" in s:
            for m in RE_V6.finditer(s):
                try:
                    v6.append(ipaddress.IPv6Network(m.group(1), strict=False))
                except ValueError:
                    pass
    return merge(iv), n_entries, merge(wide), v6


def load_cidr_file(path):
    iv, _, _, v6 = parse_text(read_bytes(path))
    return iv, v6
