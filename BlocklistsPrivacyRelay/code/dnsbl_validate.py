"""Validate the T8 DNSBL sample (referee comment A2): response codes, controls, failure rate.

Light re-run: RFC 5782 test points and real positive controls (Tor exits) for every zone, plus a 10% random
subset of the original targets, each re-queried on its zones with the DNS response code recorded
(NOERROR answer / NXDOMAIN / SERVFAIL / REFUSED / timeout). The original run (dnsbl_sample.py) recorded
every socket.gaierror as "not listed"; this run measures how often that hid a failure, and how well
the two runs agree.

Usage (folder root):
    python -I code/dnsbl_validate.py data/public/dnsbl_sample_2026-12-13 data/public/dnsbl_validate_<date> 0.10
    python -I code/dnsbl_validate.py --summary data/public/dnsbl_sample_2026-12-13 data/public/dnsbl_validate_<date> results/dnsbl_validate_<date>.md
"""
import csv
import ipaddress
import os
import random
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

import dns.exception
import dns.resolver

ZONES_V4 = ["bl.spamcop.net", "dnsbl.dronebl.org", "psbl.surriel.com", "bl.mailspike.net",
            "spam.spamrats.com", "dnsbl.spfbl.net", "all.s5h.net", "bl.0spam.org"]
ZONES_V6 = ["dnsbl.dronebl.org", "dnsbl.spfbl.net", "bl.0spam.org", "bl.mailspike.net"]
# RFC 5782 section 5: test addresses
TEST_V4_POS, TEST_V4_NEG = "127.0.0.2", "127.0.0.1"
TEST_V6_POS, TEST_V6_NEG = "::ffff:7f00:2", "::ffff:7f00:1"


def rev(ip):
    a = ipaddress.ip_address(ip)
    if a.version == 4:
        return ".".join(reversed(ip.split(".")))
    return ".".join(reversed(a.exploded.replace(":", "")))


def make_resolver():
    """System resolvers, keeping only those that answer the RFC 5782 test point (on the measurement
    laptop only the local router, a local recursive resolver, answered; the ISP servers configured on Wi-Fi timed out)."""
    sysres = dns.resolver.Resolver()
    ok = []
    for ns in sysres.nameservers:
        r = dns.resolver.Resolver(configure=False)
        r.nameservers, r.timeout, r.lifetime = [ns], 3.0, 3.0
        if query(r, TEST_V4_POS, "bl.spamcop.net")[0] == "NOERROR":
            ok.append(ns)
    r = dns.resolver.Resolver(configure=False)
    r.nameservers = ok or sysres.nameservers
    r.timeout, r.lifetime = 4.0, 10.0
    return r


def query(res, ip, zone):
    name = f"{rev(ip)}.{zone}"
    t0 = time.time()
    try:
        ans = res.resolve(name, "A", raise_on_no_answer=False)
        ips = sorted(r.address for r in ans) if ans.rrset else []
        rc = "NOERROR" if ips else "NODATA"
        return rc, ",".join(ips), round(time.time() - t0, 3)
    except dns.resolver.NXDOMAIN:
        return "NXDOMAIN", "", round(time.time() - t0, 3)
    except dns.resolver.NoNameservers as e:
        msg = str(e)
        rc = "REFUSED" if "REFUSED" in msg else "SERVFAIL"
        return rc, "", round(time.time() - t0, 3)
    except (dns.exception.Timeout, dns.resolver.LifetimeTimeout):
        return "TIMEOUT", "", round(time.time() - t0, 3)
    except Exception as e:  # noqa: BLE001
        return "ERR:" + type(e).__name__, "", round(time.time() - t0, 3)


def load_tsv(path):
    with open(path, encoding="utf-8") as f:
        return [r for r in csv.reader(f, delimiter="\t") if r]


def run(sample_dir, out_dir, frac):
    os.makedirs(out_dir, exist_ok=True)
    rng = random.Random(20261213)
    targets = load_tsv(os.path.join(sample_dir, "targets.tsv"))  # set, ip, v4|v6
    orig = {(r[0], r[1], r[2]): (r[3] if len(r) > 3 else "") for r in load_tsv(os.path.join(sample_dir, "answers.tsv"))}
    jobs = []
    # controls
    for z in ZONES_V4:
        jobs += [("control_rfc5782_pos", TEST_V4_POS, z), ("control_rfc5782_neg", TEST_V4_NEG, z)]
    for z in ZONES_V6:
        jobs += [("control_rfc5782_pos_v6", TEST_V6_POS, z), ("control_rfc5782_neg_v6", TEST_V6_NEG, z)]
    tor = [r[1] for r in targets if r[0] == "vendor_tor_exits_bulk" and r[2] == "v4"]
    for ip in rng.sample(tor, min(10, len(tor))):
        jobs += [("control_tor", ip, z) for z in ZONES_V4]
    # 10% subset per set
    by_set = defaultdict(list)
    for s, ip, fam in targets:
        by_set[(s, fam)].append(ip)
    for (s, fam), ips in sorted(by_set.items()):
        k = max(1, round(frac * len(ips)))
        for ip in rng.sample(ips, k):
            for z in (ZONES_V4 if fam == "v4" else ZONES_V6):
                jobs.append((s, ip, z))
    res = make_resolver()
    out = os.path.join(out_dir, "answers.tsv")
    with open(os.path.join(out_dir, "meta.txt"), "w", encoding="utf-8") as f:
        f.write(f"started {time.strftime('%Y-%m-%d %H:%M:%S')}\nresolvers {res.nameservers}\n"
                f"jobs {len(jobs)}\nfraction {frac}\nseed 20261213\n")
    done = 0
    with open(out, "w", encoding="utf-8", newline="") as f, ThreadPoolExecutor(16) as ex:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["set", "ip", "zone", "rcode", "answer", "seconds", "orig_answer"])
        for (s, ip, z), (rc, a, sec) in zip(jobs, ex.map(lambda j: query(res, j[1], j[2]), jobs)):
            w.writerow([s, ip, z, rc, a, sec, orig.get((s, ip, z), "")])
            done += 1
            if done % 2000 == 0:
                f.flush()
                print(done, "of", len(jobs), flush=True)
    with open(os.path.join(out_dir, "meta.txt"), "a", encoding="utf-8") as f:
        f.write(f"finished {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
    print(out)


POLICY = {"dnsbl.spfbl.net": {"127.0.0.4", "127.0.0.5"}}


def listed(z, a):
    return bool(a) and any(c not in POLICY.get(z, set()) for c in a.split(","))


def summary(sample_dir, out_dir, md):
    rows = load_tsv(os.path.join(out_dir, "answers.tsv"))[1:]
    meta = open(os.path.join(out_dir, "meta.txt"), encoding="utf-8").read().strip()
    L = ["# DNSBL validation (light re-run, referee comment A2)", "", "```", meta, "```", "",
         "## Controls", "", "| Control | Zone | rcode | Answer |", "|---|---|---|---|"]
    for s, ip, z, rc, a, *_ in rows:
        if s.startswith("control_rfc5782"):
            L.append(f"| {s} ({ip}) | {z} | {rc} | {a or '-'} |")
    tor = [r for r in rows if r[0] == "control_tor"]
    tz = defaultdict(lambda: [0, 0])
    for s, ip, z, rc, a, *_ in tor:
        tz[z][1] += 1
        tz[z][0] += listed(z, a)
    L += ["", "Tor exits (10, real positive control): listed / queried per zone: " +
          "; ".join(f"{z} {v[0]}/{v[1]}" for z, v in sorted(tz.items())), ""]
    sub = [r for r in rows if not r[0].startswith("control_")]
    L += ["## Response codes in the 10% subset, per zone", "", "| Zone | Queries | NOERROR | NXDOMAIN | NODATA | SERVFAIL | REFUSED | TIMEOUT | other | Failure share |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    per = defaultdict(Counter)
    for s, ip, z, rc, *_ in sub:
        per[z][rc if rc in ("NOERROR", "NXDOMAIN", "NODATA", "SERVFAIL", "REFUSED", "TIMEOUT") else "other"] += 1
    tot = Counter()
    for z in sorted(per):
        c = per[z]
        n = sum(c.values())
        fail = c["SERVFAIL"] + c["REFUSED"] + c["TIMEOUT"] + c["other"]
        tot.update(c)
        L.append(f"| {z} | {n} | {c['NOERROR']} | {c['NXDOMAIN']} | {c['NODATA']} | {c['SERVFAIL']} | {c['REFUSED']} | {c['TIMEOUT']} | {c['other']} | {100*fail/n:.2f}% |")
    n = sum(tot.values())
    fail = tot["SERVFAIL"] + tot["REFUSED"] + tot["TIMEOUT"] + tot["other"]
    L.append(f"| **all** | {n} | {tot['NOERROR']} | {tot['NXDOMAIN']} | {tot['NODATA']} | {tot['SERVFAIL']} | {tot['REFUSED']} | {tot['TIMEOUT']} | {tot['other']} | **{100*fail/n:.2f}%** |")
    # agreement with the original run
    agree = Counter()
    for s, ip, z, rc, a, sec, o in sub:
        if rc not in ("NOERROR", "NXDOMAIN", "NODATA"):
            agree["failed now"] += 1
            continue
        agree[(listed(z, o), listed(z, a))] += 1
    L += ["", "## Agreement with the original run (abuse-listed yes/no, successful re-queries only)", "",
          f"- both not listed: {agree[(False, False)]}", f"- both listed: {agree[(True, True)]}",
          f"- listed before, not now: {agree[(True, False)]}", f"- not listed before, listed now: {agree[(False, True)]}",
          f"- failed in this run: {agree['failed now']}", ""]
    # per-set abuse share now vs before (subset)
    L += ["## Abuse-listed share in the subset, original vs re-run (any zone; v4)", "",
          "| Set | Addresses | Original | Re-run |", "|---|---|---|---|"]
    per_ip = defaultdict(lambda: [False, False])
    fam = {}
    for s, ip, z, rc, a, sec, o in sub:
        per_ip[(s, ip)][0] |= listed(z, o)
        per_ip[(s, ip)][1] |= listed(z, a)
        fam[(s, ip)] = ":" in ip
    by = defaultdict(lambda: [0, 0, 0])
    for (s, ip), (o, a) in per_ip.items():
        if fam[(s, ip)]:
            continue
        by[s][0] += 1
        by[s][1] += o
        by[s][2] += a
    for s in sorted(by):
        n_, o_, a_ = by[s]
        L.append(f"| {s} | {n_} | {100*o_/n_:.1f}% | {100*a_/n_:.1f}% |")
    with open(md, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(md)


if __name__ == "__main__":
    if sys.argv[1] == "--summary":
        summary(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        run(sys.argv[1], sys.argv[2], float(sys.argv[3]))
