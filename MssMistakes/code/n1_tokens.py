"""Network classes for N1 from ASN-name tokens (concepts and tokens only; cleared for the paper 2026-12-16).

Usage (from the paper folder):
    python -I code/n1_tokens.py results/B11_capped.csv

Classes are checked in this order; the first match wins:
  secure_gateway  corporate / security web gateways and filtering proxies (ASN words + header-vendor names)
  mobile_list     a fixed list of large mobile-carrier ASNs
  mobile_name     mobile-carrier words in the ASN name
  apple           Apple's own network (ASN name / AS714)
  hosting         hosting / cloud / datacenter words in the ASN name, minus ISP words
  cloud_platform  cloud and media platforms that act for users (server-side ad insertion concept)
  router_isp      fixed ISPs known to put a different OS stack (home router / gateway) in front of users
  other           everything else (mostly fixed-line ISPs)
Order: secure_gateway, apple, mobile_list, mobile_name, hosting, cloud_platform, router_isp, other.
"""
import csv
import sys
from collections import defaultdict

SECURE_GATEWAY = ["opera software", "onavo mobile", "iboss", "bluecoat", "blue coat", "trustwave",
                  "scansafe", "websense", "ironport", "zscaler", "messagelabs", "symantec", "forcepoint",
                  "blackspider", "cisco cloud", "web security", "cloudmosa", "instart logic", "opendns",
                  "cisco-umbrella", "apple engineering", "apple-engineering", "netskope", "menlo-security",
                  "skyhigh",
                  # vendors the allow-list recognises by proxy headers, used here as ASN-name words (added 2026-12-16)
                  "cisco systems", "cisco-", "mcafee", "barracuda", "gfi software", "securly", "smoothwall",
                  "trend micro", "ucweb", "digital arts", "realitymine", "threatpulse", "america online"]
SECURE_GATEWAY_ALL = [("eset", "r.o."), ("palo", "alto", "net")]

APPLE = ["apple inc", "apple-engineering", "apple engineering"]   # also Apple's 17.0.0.0/8 (needs client IP)

# cloud and media platforms that send traffic on behalf of users (server-side ad insertion concept)
CLOUD_PLATFORM = ["microsoft", "cloudflare", "google-cloud-platform", "digital ocean", "appnex", "triton",
                  "spotx", "radionomy", "zattoo", "soundstack",
                  "fastly"]   # added 2026-12-16: Private Relay egress operator (PeeringDB check, N1 §5.21)
CLOUD_PLATFORM_ASNS = {"202708"}

MOBILE_ASNS = {"21928", "9644", "38266", "6614", "22394", "20057", "10507", "55836", "45609", "6167", "45271"}
MOBILE_NAME = ["spcs", "sprint", "hutchison", "mobile", "movil", "gprs", "indosat", "cellco", "orange",
               "vodacom", "vodafone", "cellular", "reliance jio infocomm"]
MOBILE_NAME_ALL = [("att", "mobility"), ("at&t", "mobility"), ("att", "wireless"), ("at&t", "wireless")]

HOSTING = ["micfo, ", " linode", "youtube", "hetzner", "alibaba", "softlayer", "digitalocean", "leaseweb",
           "rackspace", "linode", "amazon.", "amazon-", "cloudie ", "cloudprovider", "huawei clouds",
           "colocrossing", "clouvider", "packethub", "datacamp", "contabo", "data-center", "nexeon",
           "endoffice", "choopa", " cloud ", "ipxo", "host ", "-host", "webnet", "hosting", "datacenter",
           "data center", "servers", "hostpapa", "logicweb", "hostkey", "ultahost"]
HOSTING_ALL_NOT = [("google", ("fiber", "wifi")), ("amazon ", ("wifi",))]   # token, unless any of these
HOSTING_EXCEPT = ["service provider", "isp"]                                 # ISP words cancel hosting

ROUTER_ISP_ALL = [("telecom", "italia"), ("telefonica", "o2", "uk"), ("telefonica", "espana"),
                  ("vodafone", "nl", "infrastructure"), ("vodafone", "libertel"), ("ee limited",)]


def has_all(n, toks):
    return all(t in n for t in toks)


def classify(asn, name):
    n = (name or "").lower()
    if any(t in n for t in SECURE_GATEWAY) or any(has_all(n, t) for t in SECURE_GATEWAY_ALL):
        return "secure_gateway"
    if any(t in n for t in APPLE) or asn == "714":
        return "apple"
    if asn in MOBILE_ASNS:
        return "mobile_list"
    if any(t in n for t in MOBILE_NAME) or any(has_all(n, t) for t in MOBILE_NAME_ALL):
        return "mobile_name"
    host = any(t in n for t in HOSTING) or any(t in n and not any(x in n for x in nots)
                                               for t, nots in HOSTING_ALL_NOT)
    if host and not any(x in n for x in HOSTING_EXCEPT):
        return "hosting"
    if any(t in n for t in CLOUD_PLATFORM) or asn in CLOUD_PLATFORM_ASNS:
        return "cloud_platform"
    if any(has_all(n, t) for t in ROUTER_ISP_ALL):
        return "router_isp"
    return "other"


def main():
    rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
    last = max(r["date"] for r in rows)
    agg = defaultdict(lambda: [0, 0.0, 0.0, 0.0, 0.0, set()])
    names = defaultdict(list)
    trend = defaultdict(lambda: [0, 0.0])
    for r in rows:
        c = classify(r["asn"], r["as_name"])
        k6 = "v6" if r["v6"] == "true" else "v4"
        n = int(r["tests_cap10"])
        trend[(c, k6, r["date"])][0] += n
        trend[(c, k6, r["date"])][1] += n * float(r["pct_lt_1400_cap10"] or 0) / 100
        if r["date"] != last:
            continue
        a = agg[(c, k6)]
        a[0] += n
        for i, col in enumerate(["pct_lt_1420_cap10", "pct_lt_1400_cap10", "pct_lt_1380_cap10", "pct_lt_1360_cap10"]):
            a[i + 1] += n * float(r[col] or 0) / 100
        a[5].add(r["asn"])
        names[(c, k6)].append((n, r["as_name"][:30], r["pct_lt_1400_cap10"]))
    tot = defaultdict(float)
    for (c, k6), a in agg.items():
        tot[k6] += a[2]
    print(f"date {last}, cap10. cols: tests ASNs <1420 <1400 <1380 <1360 share_of_all_low(<1400)")
    for (c, k6), a in sorted(agg.items(), key=lambda kv: (kv[0][1], -kv[1][0])):
        t = a[0]
        print(f"{k6} {c:15s} {t:>9} {len(a[5]):>5} " + " ".join(f"{100*v/t:5.1f}" for v in a[1:5])
              + f"  {100*a[2]/tot[k6]:5.1f}%")
        for x in sorted(names[(c, k6)], reverse=True)[:5]:
            print("      ", x)
    print("\ntrend <1400 cap10 by class (every 4th date):")
    dates = sorted({d for (_, _, d) in trend})
    for c in ["mobile_list", "mobile_name", "hosting", "cloud_platform", "apple", "secure_gateway", "router_isp", "other"]:
        for k6 in ["v4", "v6"]:
            s = [f"{d[2:7]}:{100*trend[(c,k6,d)][1]/trend[(c,k6,d)][0]:.0f}" for d in dates[::4]
                 if trend[(c, k6, d)][0] >= 1000]
            print(f"  {c:15s} {k6} " + " ".join(s))


if __name__ == "__main__":
    main()
