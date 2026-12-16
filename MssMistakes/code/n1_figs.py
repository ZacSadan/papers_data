"""Build pgfplots code for the threshold-sweep and MSS-CDF figures (Paper.tex).

Input:  results/derived/sweep.csv, results/derived/cdf_by_class.csv (from n1_b20_b23.py)
Output: results/derived/fig_sweep.tex, results/derived/fig_cdf.tex (pasted into Paper.tex)
Run from the N1 folder: python code/n1_figs.py
"""
import csv
from collections import defaultdict

SWEEP = "results/derived/sweep.csv"
CDF = "results/derived/cdf_by_class.csv"

sweep = defaultdict(list)
for r in csv.DictReader(open(SWEEP, encoding="utf-8")):
    sweep[(r["v"], r["group"])].append((int(r["threshold"]), float(r["pct_below"])))

cdf = defaultdict(list)
for r in csv.DictReader(open(CDF, encoding="utf-8")):
    cdf[(r["v"], r["class"])].append((int(r["mss"]), 100 * float(r["cdf"])))

STY = {
    "background (unlabelled)": ("black, very thick", "Unlabelled tests"),
    "Mullvad WireGuard (same /24 or /48)": ("red!75!black, thick, mark=*, mark size=1pt", "Mullvad WireGuard blocks"),
    "Private Relay (all)": ("blue!70!black, thick, dashed", "Private Relay, all"),
    "X4BNet VPN ranges": ("orange!80!black, thick, dotted", "X4BNet VPN ranges"),
}
CLS = {
    "mobile_list": ("red!75!black, thick", "Mobile list"),
    "mobile_name": ("orange!80!black, thick, dashdotted", "Mobile name"),
    "other": ("black, very thick", "Other (mostly fixed ISPs)"),
    "hosting": ("green!50!black, thick, dashed", "Hosting"),
    "cloud_platform": ("blue!70!black, thick, dotted", "Cloud platform"),
    "secure_gateway": ("gray, thick, densely dashed", "Secure web gateway"),
}


def coords(pts, lo=1200, hi=1460):
    return " ".join(f"({x},{y:.1f})" for x, y in sorted(pts) if lo <= x <= hi)


def axis(v, title, hi, legend, body):
    return rf"""\begin{{axis}}[
  width=0.52\linewidth, height=5.6cm,
  xmin=1200, xmax={hi}, ymin=0, ymax=100,
  xtick={{1200,1260,1320,1380,1440}},
  xticklabel style={{/pgf/number format/1000 sep=, font=\scriptsize}},
  yticklabel style={{font=\scriptsize}},
  title={{{title}}}, title style={{font=\small}},
  grid=major, grid style={{gray!20}},
  {legend}
]
{body}\end{{axis}}"""


def sweep_fig():
    out = []
    for i, (v, hi) in enumerate((("v4", 1460), ("v6", 1450))):
        body = ""
        for g, (sty, lab) in STY.items():
            if (v, g) not in sweep:
                continue
            body += f"\\addplot[{sty}] coordinates {{{coords(sweep[(v, g)], hi=hi)}}};\n"
            body += f"\\addlegendentry{{{lab}}}\n"
        body += r"\draw[gray, densely dashed] (axis cs:1400,0) -- (axis cs:1400,100);" + "\n"
        leg = ("xlabel={Threshold $T$ (MSS)}, ylabel={Tests with MSS $<T$ (\\%)}, "
               "legend columns=2, legend style={font=\\scriptsize, /tikz/every even column/.append style={column sep=6pt}}, legend to name=legsweep,"
               if i == 0 else "xlabel={Threshold $T$ (MSS)},")
        if i == 1:
            body = body.replace("\\addlegendentry", "%\\addlegendentry")
        out.append(axis(v, "IPv4" if v == "v4" else "IPv6", hi, leg, body))
    return ("\\begin{tikzpicture}\n" + out[0] + "\n\\end{tikzpicture}\\hfill\n\\begin{tikzpicture}\n" + out[1]
            + "\n\\end{tikzpicture}\n\n\\vspace{2pt}\\ref{legsweep}\n")


def cdf_fig():
    out = []
    for i, v in enumerate(("v4", "v6")):
        body = ""
        for c, (sty, lab) in CLS.items():
            if (v, c) not in cdf or (v == "v6" and c == "secure_gateway"):
                continue
            pts = [q for q in cdf[(v, c)] if q[0] <= 1460]
            pts = pts + [(1470, pts[-1][1])]  # carry the last step past 1460 so the final jump is visible
            body += f"\\addplot[{sty}, const plot] coordinates {{{coords(pts, hi=1470)}}};\n"
            body += f"\\addlegendentry{{{lab}}}\n"
        body += r"\draw[gray, densely dashed] (axis cs:1400,0) -- (axis cs:1400,100);" + "\n"
        leg = ("xlabel={MSS}, ylabel={Tests with MSS $\\le x$ (\\%)}, "
               "legend columns=3, legend style={font=\\scriptsize, /tikz/every even column/.append style={column sep=6pt}}, legend to name=legcdf,"
               if i == 0 else "xlabel={MSS},")
        if i == 1:
            body = body.replace("\\addlegendentry", "%\\addlegendentry")
        out.append(axis(v, "IPv4" if v == "v4" else "IPv6", 1470, leg, body))
    return ("\\begin{tikzpicture}\n" + out[0] + "\n\\end{tikzpicture}\\hfill\n\\begin{tikzpicture}\n" + out[1]
            + "\n\\end{tikzpicture}\n\n\\vspace{2pt}\\ref{legcdf}\n")


open("results/derived/fig_sweep.tex", "w", encoding="utf-8").write(sweep_fig())
open("results/derived/fig_cdf.tex", "w", encoding="utf-8").write(cdf_fig())
print("wrote results/derived/fig_sweep.tex, fig_cdf.tex")
