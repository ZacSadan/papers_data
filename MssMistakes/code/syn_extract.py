"""Extract the client SYN fields from M-Lab ndt pcap archives (.tgz of <UUID>.pcap.gz).

Usage: python -I code/syn_extract.py <archive.tgz> <out.csv>

Reads the archive in memory (nothing is unpacked to disk). Output has NO IP addresses:
uuid, v6, ttl_or_hlim, ip_len, df, ipid_zero, win, mss, wscale, opts (p0f-style order),
ts_present, sack_ok, syn_count, link, error.
"""
import csv
import gzip
import io
import struct
import sys
import tarfile


def parse_tcp_opts(b):
    out, mss, ws, ts, sok = [], None, None, False, False
    i = 0
    while i < len(b):
        k = b[i]
        if k == 0:
            out.append('eol')
            break
        if k == 1:
            out.append('nop')
            i += 1
            continue
        if i + 1 >= len(b):
            out.append('bad')
            break
        ln = b[i + 1]
        if ln < 2 or i + ln > len(b):
            out.append('bad')
            break
        v = b[i + 2:i + ln]
        if k == 2 and ln == 4:
            mss = struct.unpack('!H', v)[0]
            out.append('mss')
        elif k == 3 and ln == 3:
            ws = v[0]
            out.append('ws')
        elif k == 4:
            sok = True
            out.append('sok')
        elif k == 8 and ln == 10:
            ts = True
            out.append('ts')
        else:
            out.append('?%d' % k)
        i += ln
    return ','.join(out), mss, ws, ts, sok


def ip_payload(link, pkt):
    """Return the IP packet bytes for the link types M-Lab uses."""
    if link == 1:  # Ethernet
        if len(pkt) < 14:
            return None
        et = struct.unpack('!H', pkt[12:14])[0]
        off = 14
        while et in (0x8100, 0x88a8) and len(pkt) >= off + 4:  # VLAN tags
            et = struct.unpack('!H', pkt[off + 2:off + 4])[0]
            off += 4
        return pkt[off:] if et in (0x0800, 0x86DD) else None
    if link in (101, 12, 14):  # raw IP
        return pkt
    if link == 113:  # Linux cooked
        return pkt[16:]
    if link == 276:  # Linux cooked v2
        return pkt[20:]
    return None


def first_syn(data):
    """data: bytes of a classic pcap file. Returns dict of SYN fields or error."""
    if len(data) < 24:
        return {'error': 'short'}
    magic = data[:4]
    if magic in (b'\xd4\xc3\xb2\xa1', b'\x4d\x3c\xb2\xa1'):
        e = '<'
    elif magic in (b'\xa1\xb2\xc3\xd4', b'\xa1\xb2\x3c\x4d'):
        e = '>'
    else:
        return {'error': 'not_pcap(%s)' % magic.hex()}
    link = struct.unpack(e + 'I', data[20:24])[0] & 0x0FFFFFFF
    p = 24
    syns = 0
    res = None
    while p + 16 <= len(data):
        incl = struct.unpack(e + 'I', data[p + 8:p + 12])[0]
        pkt = data[p + 16:p + 16 + incl]
        p += 16 + incl
        ip = ip_payload(link, pkt)
        if not ip:
            continue
        ver = ip[0] >> 4
        if ver == 4 and len(ip) >= 20:
            ihl = (ip[0] & 15) * 4
            if ip[9] != 6:
                continue
            tcp = ip[ihl:]
            hop = ip[8]
            iplen = struct.unpack('!H', ip[2:4])[0]
            flags_frag = struct.unpack('!H', ip[6:8])[0]
            df = int(bool(flags_frag & 0x4000))
            ipid0 = int(struct.unpack('!H', ip[4:6])[0] == 0)
            v6 = 0
        elif ver == 6 and len(ip) >= 40:
            if ip[6] != 6:  # no extension headers expected on SYNs
                continue
            tcp = ip[40:]
            hop = ip[7]
            iplen = 40 + struct.unpack('!H', ip[4:6])[0]
            df, ipid0, v6 = '', '', 1
        else:
            continue
        if len(tcp) < 20:
            continue
        fl = tcp[13]
        if (fl & 0x02) and not (fl & 0x10):  # SYN without ACK = client SYN
            syns += 1
            if res is None:
                doff = (tcp[12] >> 4) * 4
                opts, mss, ws, ts, sok = parse_tcp_opts(tcp[20:doff])
                res = dict(v6=v6, ttl_or_hlim=hop, ip_len=iplen, df=df, ipid_zero=ipid0,
                           win=struct.unpack('!H', tcp[14:16])[0], mss=mss, wscale=ws,
                           opts=opts, ts_present=int(ts), sack_ok=int(sok), link=link)
    if res is None:
        return {'error': 'no_syn', 'link': link, 'syn_count': 0}
    res['syn_count'] = syns
    return res


def main(arc, out):
    cols = ['uuid', 'v6', 'ttl_or_hlim', 'ip_len', 'df', 'ipid_zero', 'win', 'mss', 'wscale',
            'opts', 'ts_present', 'sack_ok', 'syn_count', 'link', 'error']
    n = 0
    with tarfile.open(arc, 'r:gz') as t, open(out, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for m in t:
            if not m.isfile() or not m.name.endswith('.pcap.gz'):
                continue
            uuid = m.name.rsplit('/', 1)[-1][:-len('.pcap.gz')]
            try:
                raw = gzip.decompress(t.extractfile(m).read())
                r = first_syn(raw)
            except Exception as ex:  # keep going on a bad file
                r = {'error': 'exc:' + type(ex).__name__}
            r['uuid'] = uuid
            w.writerow(r)
            n += 1
    print('files', n, '->', out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
