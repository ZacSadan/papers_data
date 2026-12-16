import csv,json,re,sys,collections as C
MOB=re.compile(r'mobil|wireless|cellular|celular|jio|t-mobile|tmobile|vodafone|airtel|telcel|movil|móvil|vivo|claro|tim |\btim\b|mts|megafon|beeline|vimpelcom|tele2|telkomsel|indosat|xl axiata|smart comm|globe telecom|ooredoo|zain|etisalat|stc|mtn|safaricom|digi|maxis|celcom|ais|dtac|true move|viettel|mobifone|softbank|kddi|ntt docomo|docomo|rakuten|sk telecom|lg uplus|kt corp|chunghwa|far eastone|three|hutchison|\bo2\b|ee limited|orange mobile|bouygues|free mobile|play|plus|polkomtel|t-mobile|verizon wireless|cellco|at&t mobility|us cellular|sprint|tracfone|telus mobility|rogers wireless|bell mobility|optus|telstra mobile|turkcell|vodacom|cell c|mobitel|dialog|robi|grameenphone|banglalink|jazz|telenor|ufone|zong|ncell|pldt', re.I)
HOST=re.compile(r'm247|datacamp|digitalocean|ovh|hetzner|amazon|aws|google|microsoft|azure|linode|akamai|vultr|choopa|constant|leaseweb|cloudflare|mullvad|packethub|proton|tefincom|nord|clouvider|cdn77|zscaler|netskope|oracle|alibaba|tencent|contabo|ionos|hostinger|scaleway|online s\.a\.s|colocrossing|hostroyale|psychz|quadranet|servers\.com|g-core|gcore|datapacket|xtom|hivelocity|incapsula|fastly|zenlayer|cogent|hurricane|level 3|lumen|ipxo|stark|aeza|frantech|buyvm|private layer|tzulo|performive|31173 services|global secure layer|vpn|proxy|hosting|data ?cent|cloud|server|colo', re.I)
def load(f):
    rows=[]
    for r in csv.DictReader(open(f,encoding='utf-8')):
        rows.append(dict(v6=r['v6']=='true',asn=r['asn'],name=r['as_name'],cc=r['cc'],n=int(r['tests']),p=float(r['pct_lt_1400_equiv'])))
    return rows
def cls(r):
    if HOST.search(r['name'] or ''): return 'hosting/VPN'
    if MOB.search(r['name'] or ''): return 'mobile'
    return 'fixed/other'
for f in sys.argv[1:]:
    R=load(f); print(f"\n######## {f}: {len(R)} ASN rows, {sum(r['n'] for r in R):,} tests (ASNs with >=500 tests)")
    for v6 in (False,True):
        S=[r for r in R if r['v6']==v6]; N=sum(r['n'] for r in S)
        print(f"  {'IPv6' if v6 else 'IPv4'}: tests {N:,}  weighted <1400-equiv {sum(r['n']*r['p'] for r in S)/N:.1f}%  ASNs {len(S)}, with >=20% low: {sum(r['p']>=20 for r in S)} ({100*sum(r['p']>=20 for r in S)/len(S):.0f}%)")
        g=C.defaultdict(list)
        for r in S: g[cls(r)].append(r)
        for k,v in sorted(g.items()):
            n=sum(r['n'] for r in v); print(f"      {k:12s} ASNs {len(v):4d} tests {n:>10,}  weighted low {sum(r['n']*r['p'] for r in v)/n:5.1f}%  ASNs>=20%: {sum(r['p']>=20 for r in v)}")
    print("  Top 15 IPv4 ASNs by tests:")
    for r in sorted([r for r in R if not r['v6']],key=lambda r:-r['n'])[:15]: print(f"     {r['n']:>8,} {r['p']:5.1f}%  {cls(r):12s} {r['cc']} {r['name'][:45]}")
    print("  IPv4 hosting/VPN rows:")
    for r in sorted([r for r in R if not r['v6'] and cls(r)=='hosting/VPN'],key=lambda r:-r['n'])[:15]: print(f"     {r['n']:>8,} {r['p']:5.1f}%  {r['cc']} {r['name'][:45]}")
