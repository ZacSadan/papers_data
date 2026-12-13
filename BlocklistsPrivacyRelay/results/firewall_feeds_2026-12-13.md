# Firewall-package feeds × shared-egress sets (2026-12-13)

Feeds offered by OpenWrt banIP (`banip.feeds`) and pfSense pfBlockerNG (`pfblockerng_feeds.json`). 100 IPv4 feeds parsed, 41 failed or empty. Cell = share of the set's IPv4 addresses on the feed. Feeds that hit nothing in any set are listed only at the end.

| Feed (package:name) | Feed IPv4 | Apple | WARP | Google VPN | Chrome IPP | Zscaler | Cisco SIG | Netskope | MS GSA | FortiSASE | Starlink | Tor |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| banIP:uceprotect3 | 364,970,543 | 0 | 0 | **100.00%** | 0 | 1.32% | 0 | 0 | 0 | **29.31%** | **96.45%** | **31.08%** |
| banIP:vpn | 3,338,038 | **100.00%** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **20.39%** |
| banIP:vpndc | 408,739,543 | **81.25%** | 0 | **100.00%** | 0 | 1.32% | **7.81%** | 0.77% | **100.00%** | **36.89%** | 0.03% | **51.55%** |
| banIP:uceprotect2 | 259,629,819 | **66.11%** | 1.37% | 0 | 0 | 0.58% | 0 | 0 | 0 | 0.08% | 3.04% | **39.20%** |
| banIP:firehol4 | 9,291,665 | 0.01% | 0.04% | 0 | 0 | **11.03%** | **33.33%** | 0.00% | 0 | 0.00% | 0.12% | **49.20%** |
| pfB:SFS/SFS_IPs | 496,110 | 1.13% | 0.25% | 0.14% | 0 | 0.09% | 0.01% | 0.03% | 0.00% | 0.01% | 0.32% | **82.26%** |
| pfB:SFS/SFS_IPs | 282,632 | 0.68% | 0.20% | 0.06% | 0 | 0.05% | 0.01% | 0.01% | 0.00% | 0.00% | 0.21% | **78.24%** |
| pfB:MAIL/Toastedspam | 2,592,936 | 0 | 0.41% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.22% | 2.12% |
| banIP:abuseipdb | 119,851 | 0 | 0.31% | 0 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0.03% | **72.55%** |
| pfB:SFS/SFS_IPs | 166,031 | 0.27% | 0.14% | 0.03% | 0 | 0.03% | 0.00% | 0.00% | 0 | 0.00% | 0.16% | **72.63%** |
| banIP:becyber | 106,054 | 0 | 0.10% | 0 | 0 | 0.00% | 0.00% | 0 | 0 | 0 | 0.02% | **60.12%** |
| pfB:SFS/SFS_IPs | 49,199 | 0.09% | 0.07% | 0.02% | 0 | 0.01% | 0.00% | 0.00% | 0 | 0.00% | 0.04% | **57.32%** |
| pfB:AWS_4/AWS | 101,982,153 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.03% | 0 | 0 |
| banIP:uceprotect1 | 121,996 | 0.00% | 0.03% | 0 | 0 | 0.00% | 0.00% | 0 | 0 | 0 | 0.08% | **7.96%** |
| pfB:PRI4/Myip_BL | 198,011 | 0.01% | 0.03% | 0 | 0 | 0.01% | 0 | 0.01% | 0 | 0 | 0.00% | **27.22%** |
| banIP:ipexdbl | 236,587 | 0.01% | 0.03% | 0 | 0 | 0 | 0.00% | 0 | 0 | 0 | 0.01% | **26.54%** |
| pfB:SFS/SFS_IPs | 11,147 | 0.02% | 0.02% | 0.01% | 0 | 0.00% | 0 | 0.00% | 0 | 0 | 0.01% | **24.79%** |
| banIP:debl, pfB:PRI3/BlockListDE_All | 23,964 | 0 | 0.02% | 0 | 0 | 0 | 0.00% | 0 | 0 | 0 | 0.00% | 0.68% |
| banIP:firehol2 | 33,274 | 0 | 0.02% | 0 | 0 | 0 | 0.00% | 0 | 0 | 0 | 0.01% | 1.44% |
| banIP:voip | 171,533 | 0.00% | 0.01% | 0 | 0 | 0.00% | 0.00% | 0 | 0 | 0.00% | 0.02% | **15.69%** |
| pfB:BlockListDE/BlockListDE_Apache | 9,411 | 0 | 0.01% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0.30% |
| banIP:turris | 9,820 | 0 | 0.01% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 3.94% |
| banIP:threatview | 15,397 | 0.00% | 0.01% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.01% | 1.59% |
| pfB:SFS/SFS_IPs | 2,344 | 0.00% | 0.01% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | **8.72%** |
| pfB:BlockListDE/BlockListDE_Bots | 2,916 | 0 | 0.01% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0.23% |
| pfB:PRI4/HoneyPot_Search | 25 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| banIP:ipsum | 17,262 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | **12.96%** |
| banIP:hagezi | 35,108 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | **12.96%** |
| banIP:doh, pfB:DoH_IP/Dibdot_DoH_IP | 1,708 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 |
| pfB:BlockListDE/BlockListDE_Brute | 941 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0.30% |
| pfB:PRI3/BotScout | 18 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| banIP:dns, pfB:DNS_4/Public_DNS4 | 64,019 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 | 0 | 0 | 0.00% | 0 |
| pfB:DNS_4/Public_DNS4 | 6,669 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 |
| banIP:ipthreat | 1,793 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 |
| pfB:DoH_IP/TheGreatWall_DoH_IP | 135 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 |
| pfB:PRI4/AZORult | 1,154 | 0.00% | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| banIP:cinsscore | 15,000 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 |
| banIP:webclient | 553 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 |
| pfB:PRI1/CINS_army | 15,000 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 |
| pfB:PRI4/CCT_IP | 554 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 |
| pfB:PRI5/MS_1 | 5,269,973 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.08% |
| banIP:backscatterer | 11,820 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 3.03% |
| banIP:firehol3 | 34,989 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0.23% |
| banIP:ipblackhole | 7,421 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0.15% |
| pfB:BlockListDE/BlockListDE_SSH | 4,125 | 0 | 0.00% | 0 | 0 | 0 | 0.00% | 0 | 0 | 0 | 0.00% | 0.08% |
| pfB:BlockListDE/BlockListDE_Email | 14,813 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 |
| pfB:BlockListDE/BlockListDE_IMAP | 6,111 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 |
| pfB:BlockListDE/BlockListDE_Mail | 14,813 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 |
| pfB:BlockListDE/BlockListDE_POP3 | 6,111 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 |
| pfB:BlockListDE/BlockListDE_Postfix | 14,813 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 |
| banIP:bruteforceblock | 1,785 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 |
| banIP:etcompromised | 1,801 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 |
| pfB:PRI1/ET_Comp | 1,801 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 |
| pfB:PRI3/DangerRulez | 1,785 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 |
| pfB:PRI4/HoneyPot_Bad | 25 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pfB:PRI4/HoneyPot_Com | 25 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pfB:PRI4/HoneyPot_IPs | 25 | 0 | 0.00% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| banIP:binarydefense | 864 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 |
| banIP:firehol1 | 611,252,545 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2.81% |
| banIP:greensnow, pfB:PRI3/GreenSnow | 2,015 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 1.06% |
| banIP:myip | 1,099 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.08% |
| banIP:spamhaus, pfB:PRI1/Spamhaus_Drop | 15,120,896 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2.81% |
| banIP:threat, pfB:PRI1/ET_Block | 15,125,253 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2.81% |
| banIP:tor, pfB:TOR/DMe_TOR_EN | 1,272 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **92.34%** |
| pfB:BlockListDE/BlockListDE_Asterisk | 375 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.08% |
| pfB:BlockListDE/BlockListDE_SIP | 375 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.08% |
| pfB:MAIL/SpamCop_SC | 51,200 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.03% | 0 |
| pfB:MAIL/SpamCop_SC | 51,200 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.03% | 0 |
| pfB:PRI4/BDS_Ban | 1,392 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | 0 |
| pfB:PRI4/HoneyPot_Harv | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.53% |
| pfB:PRI4/HoneyPot_Rule | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.53% |
| pfB:PRI4/HoneyPot_Spam | 24 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.08% |
| pfB:PRI4/Myip_BL | 1,099 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.08% |
| pfB:TOR/BDS_TOR | 5,911 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00% | **22.67%** |
| pfB:TOR/DMe_TOR_EN | 7,404 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **97.65%** |
| pfB:TOR/ET_TOR_All | 879 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **19.86%** |
| pfB:TOR/ISC_TOR | 1,386 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **100.00%** |
| pfB:TOR/RUECKGR_TOR_All | 7,386 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **97.50%** |

**Feeds with no hit in any set (22):** banIP:bogon; banIP:dshield; banIP:feodo, pfB:PRI1/Abuse_Feodo_C2; banIP:proxy; pfB:BlockListDE/BlockListDE_FTP; pfB:BlockListDE/BlockListDE_FTPD; pfB:BlockListDE/BlockListDE_Strong; pfB:Internic_4/Resolver4; pfB:MAIL/Nix_Spam; pfB:PRI1/Abuse_Feodo_C2; pfB:PRI1/Abuse_Feodo_C2; pfB:PRI1/ISC_Block; pfB:PRI2/Alienvault; pfB:PRI3/SFS_Toxic; pfB:PRI4/Botvrij_IP; pfB:PRI4/HoneyPot_Dict; pfB:PRI4/HoneyPot_Mal; pfB:PRI4/NVT_BL; pfB:Proxy_IP/Clarketm_Proxy_IP; pfB:SCANNERS/ISC_Shodan; pfB:SFS/SFS_IPs; pfB:Torrent_IP/NGOSANG_TORRENT_IP

**Failed / empty (41):** pfB:BlockListDE/BlockListDE_IRC (https://www.blocklist.de/lists/ircbot.txt (no IPv4 parsed)); pfB:MAIL/LB_BL (http://www.unsubscore.com/blacklist.txt); pfB:PRI1/Abuse_IPBL (https://ransomwaretracker.abuse.ch/downloads/RW_IPBL.txt); pfB:PRI1/Abuse_SSLBL (https://sslbl.abuse.ch/blacklist/sslipblacklist.txt (no IPv4 parsed)); pfB:PRI1/Abuse_SSLBL (https://sslbl.abuse.ch/blacklist/sslipblacklist_aggressive.txt (no IPv); pfB:PRI1/Pulsedive (https://pulsedive.com/premium?key=_API_KEY_&types=ip); pfB:PRI1/Spamhaus_eDrop (https://www.spamhaus.org/drop/edrop.txt (no IPv4 parsed)); pfB:PRI1/Talos_BL (https://talosintelligence.com/documents/ip-blacklist); pfB:PRI3/BBC_C2 (https://_API_KEY_@faf.bambenekconsulting.com/feeds/dga/c2-ipmasterlist); pfB:PRI3/BBC_C2 (https://_API_KEY_@faf.bambenekconsulting.com/feeds/dga/c2-ipmasterlist); pfB:PRI3/MDL (https://www.malwaredomainlist.com/hostslist/ip.txt); pfB:PRI3/MaxMind_BD_Proxy (https://www.maxmind.com/en/high-risk-ip-sample-list); pfB:PRI3/NoThink_SNMP_7d (https://www.nothink.org/blacklist/blacklist_snmp_week.txt); pfB:PRI3/NoThink_SSH_7d (https://www.nothink.org/blacklist/blacklist_ssh_week.txt); pfB:PRI3/NoThink_SSH_7d, pfB:PRI3/NoThink_SNMP_7d (https://www.nothink.org/blacklist/blacklist_snmp_day.txt); pfB:PRI3/NoThink_SSH_7d, pfB:PRI3/NoThink_SNMP_7d (https://www.nothink.org/blacklist/blacklist_snmp_year.txt); pfB:PRI3/NoThink_Telnet_7d (https://www.nothink.org/blacklist/blacklist_telnet_week.txt); pfB:PRI3/NoThink_Telnet_7d (https://www.nothink.org/blacklist/blacklist_telnet_day.txt); pfB:PRI3/NoThink_Telnet_7d (https://www.nothink.org/blacklist/blacklist_telnet_year.txt); pfB:PRI3/Shunlist (https://www.autoshun.org/download/?api_key=_API_KEY_&format=csv); pfB:PRI3/WatchGuard (http://www.reputationauthority.org/toptens.php); pfB:PRI4/BadIPs_30d (https://www.badips.com/get/list/any/2?age=30d); pfB:PRI4/BadIPs_30d (https://www.badips.com/get/list/any/2?age=1d); pfB:PRI4/BadIPs_30d (https://www.badips.com/get/list/any/2?age=7d); pfB:PRI4/BadIPs_30d (https://www.badips.com/get/list/any/2?age=14d); pfB:PRI4/BadIPs_30d (https://www.badips.com/get/list/any/2?age=60d); pfB:PRI4/BadIPs_30d (https://www.badips.com/get/list/any/2?age=180d); pfB:PRI4/BadIPs_30d (https://www.badips.com/get/list/any/2?age=365d); pfB:PRI4/CoinBlocker (https://zerodot1.gitlab.io/CoinBlockerLists/MiningServerIPList.txt); pfB:PRI4/Darklist (https://www.darklist.de/raw.php (no IPv4 parsed)); pfB:PRI4/ISC_Miner (https://isc.sans.edu/api/threatlist/miner (no IPv4 parsed)); pfB:PRI4/Krisk_Intel (https://kriskintel.com/feeds/ktip_malicious_Ips.txt); pfB:PRI4/Krisk_Intel_Mal (https://kriskintel.com/feeds/ktip_ransomware_feeds.txt); pfB:PRI4/Malc0de (https://malc0de.com/bl/IP_Blacklist.txt); pfB:SCANNERS/ISC_Errata (https://isc.sans.edu/api/threatlist/erratasec (no IPv4 parsed)); pfB:SCANNERS/ISC_Onyphe (https://isc.sans.edu/api/threatlist/onyphe (no IPv4 parsed)); pfB:SCANNERS/ISC_Rapid7Sonar (https://isc.sans.edu/api/threatlist/rapid7sonar (no IPv4 parsed)); pfB:SCANNERS/ISC_Shadowserver (https://isc.sans.edu/api/threatlist/shadowserver (no IPv4 parsed)); pfB:SCANNERS/Maltrail_Scanners_All (https://raw.githubusercontent.com/stamparm/maltrail/master/trails/stat); pfB:TOR/PROJECT_TOR_EN (https://check.torproject.org/torbulkexitlist); pfB:VPN_4/Ejrv_VPNv4 (https://raw.githubusercontent.com/ejrv/VPNs/master/vpn-ipv4.txt)
